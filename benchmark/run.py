"""One run: one task, one harness and one model, judged by the plugin's own verifier.

    ./run.sh run task=bill-split harness=pi model=deepseek/deepseek-v4-flash-0731

Each case runs in a folder of its own, outputs/<plugin>-<codehash>-<case>-<harness>-<model>-<start>/:
result.json, transcript.json, requests.jsonl (every model request as sent) and workspace/ (what the
harness wrote, its working directory). The harness gets the config's system prompt and the task's skill,
installed in the folder of its private home it reads skills from. A task in the skill layout
(plugins.py) gives each use case's prompt verbatim and its SKILL.md, and the use case's verifier file
judges the workspace against its stored EXPECTED. An old-layout task (tasks/<plugin>/cases.json, made by
make_cases.py) has a copy of the plugin readied (`uv sync` in the sandbox, off the clock), each case's
right answer pinned with the plugin's reference tool, a skill rendered per case (plugins.render_skill)
and the config's user message. A run makes only the runs `repeats` still needs of this code
(plugins.codehash), case, harness and model, so running again resumes. Every harness reaches OpenRouter
through proxy.py, which gives every model call the config's one provider and reasoning effort.
sweep.py runs many at once; summary.py sums them up.

`run.py prepare` (install.sh) fetches the pinned npx packages of every harness; a run does not, and
fails when they are missing.

Setup that fails (the plugin, the reference, launching the harness) fails the run with
no result. Once the harness has its work, the run always has a result: a harness that fails, for any
reason (its provider refusing a request, its runner crashing, the timeout), is recorded wrong with its
`error`, its latency and whatever it measured before it failed.

The figures, measured alike for every harness:
  * latency: this process's clock, from giving the harness its work to having its answer.
  * model time: the time a model call is in flight (through the proxy, which streams it as it comes);
    tool time: the time at least one tool runs, so tools running together count once; overhead: the rest. From the harness's standard profile (profiler.py),
    which every runner records from the harness's events. A runner that reports none fails the run.
  * input tokens: every token sent, cached or not (cache reads and writes broken out); output tokens:
    every token generated (reasoning broken out). Both as the harness accounts them.
  * cost: those tokens at the config's prices for the model, alike for every harness; the harness's own
    figures (its cost, its own clock) are kept as `reported`.
  * cpu seconds: the CPU time the run's processes used while the harness worked.
"""

import asyncio
import json
import os
import resource
from datetime import datetime
import sys
import time
import traceback
from enum import Enum
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from omegaconf import MISSING
from slimconfig import Config, Output, load_config, write_output

import plugins
from harnesses import RunnerResult, SubprocessRunner, coding_environment, fetch_npm, npm_package_cache
from profiler import accumulate_usage, normalize_usage
from proxy import Proxy

HERE = Path(__file__).resolve().parent
OUTPUTS = plugins.ROOT / "outputs"
TOKENS = ("prompt_tokens", "completion_tokens", "cached_tokens", "cache_write_tokens", "reasoning_tokens")


class Harness(Enum):
    CLAUDE = "claude"
    CODEX = "codex"
    HERMES = "hermes"
    PI = "pi"
    DSH = "dsh"


class Model(Enum):
    """The models a run may use, by OpenRouter id: each needs its prices in the config."""

    DEEPSEEK_V4_FLASH = "deepseek/deepseek-v4-flash-0731"


@dataclass
class HarnessOptions(Config):
    """A harness's runner options, beyond the model and its route to OpenRouter that every runner gets:
    its pinned npx package, its own sandbox mode and its tools."""

    package: str | None = None
    sandbox: str | None = None
    tools: str | None = None
    # The folder of the harness's home it reads skills from, where the run installs the case's skill.
    skills: str = MISSING

    def given(self) -> dict[str, str]:
        return {name: value for name, value in vars(self).items() if value is not None}


@dataclass
class OpenRouter(Config):
    """Where every harness reaches its model: OpenRouter's API root, the variable holding its key (so the
    key is never in a config), and the one provider serving every call (proxy.py pins it)."""

    base_url: str = MISSING
    api_key_env: str = MISSING
    provider: str = MISSING
    # The most request bodies uploading to OpenRouter at once, across every run on this machine (proxy.py).
    max_uploads: int = MISSING


@dataclass
class Prices(Config):
    """USD per million tokens: input sent uncached, read from the provider's cache, written to it, and output."""

    input: float = MISSING
    cached_input: float = MISSING
    cache_write: float = MISSING
    output: float = MISSING


@dataclass
class RunConfig(Config):
    # The run's plugin in tasks/, harness and model: each given on the command line, and required.
    task: str | None = MISSING
    harness: Harness | None = MISSING
    model: Model | None = MISSING
    # Finished runs each case needs of this code, harness and model: a run makes the ones missing.
    repeats: int = MISSING
    # Seconds the harness, and the reference tool, may take before the run fails; and readying the
    # plugin's Python environment, off the clock.
    timeout: float = MISSING
    sync_timeout: float = MISSING
    openrouter: OpenRouter = field(default_factory=OpenRouter)
    # The reasoning effort every model call requests, whatever the harness (proxy.py sets it).
    reasoning_effort: str = MISSING
    prices: dict[Model, Prices] = MISSING
    # The system prompt every harness is given, and the user message, with {skill} the skill's name.
    system_prompt: str = MISSING
    user_message: str = MISSING
    # Each harness's runner options (every runner also gets the model and its route to OpenRouter).
    harness_options: dict[Harness, HarnessOptions] = MISSING


@dataclass
class Result(Output):
    harness: str
    model: str
    plugin: str
    # The run's folder name, part by part: plugin, codehash (plugins.codehash), case, harness, model and the
    # local time it started, YYYYMMDDTHHMMSS.
    codehash: str
    started_at: str
    # The task (a skill-layout task's skill), the plugin's version and the case's input: a skill-layout
    # task is self-contained, so it has no plugin version or input of the plugin's (null).
    task: str
    plugin_version: str | None
    case: str
    arguments: dict[str, Any] | None
    # answer or refuse: the right outcome of the case; whether the harness's was right, and the verifier's word.
    expected_outcome: str
    correct: bool
    verdict: str
    latency_seconds: float
    model_seconds: float
    tools_seconds: float
    overhead_seconds: float
    input_tokens: int
    output_tokens: int
    cost: float
    cached_input_tokens: int
    cache_write_tokens: int
    reasoning_tokens: int
    # The first token since the harness started (null when it streams none), and the time spent streaming.
    ttft_seconds: float | None
    generation_seconds: float | None
    cpu_seconds: float
    steps: int
    model_calls: int
    tool_calls: int
    stop_reason: str
    harness_version: str | None
    # The harness's last reply; the task's output it gave (answer.json); why it refused; what failed.
    answer: str
    output: dict[str, Any] | None
    refused: str | None
    error: str | None
    # The right answer: a use case's EXPECTED, or the reference tool's answer this run pinned (null for a case
    # to decline); and an old-layout case to refuse, the reference's rejection.
    expected: dict[str, Any] | None
    reference_error: str | None
    # The harness's standard profile, and what it reports of itself (its cost, its own clock).
    profile: dict[str, Any]
    reported: dict[str, Any] | None
    # Every progress event but streamed text, stamped with seconds since the harness got its work.
    timeline: list[dict[str, Any]]
    # The run's input beyond the case: the system prompt and the prompt it gave the harness's runner (the
    # runner's own wrapping of it is the timeline's prompt event), the skill's name and the SKILL.md it got,
    # the use case (an old-layout case's id), what judged the answer (relative to the task's folder:
    # the case's verifier file, or the plugin's verifier package), its timeout, the model's prices and the
    # harness's options.
    system_prompt: str
    prompt: str
    skill_name: str
    skill: str
    use_case: str
    verifier: str
    timeout_seconds: float
    prices: dict[str, float]
    harness_options: dict[str, str]


def run_prefix(plugin: str, codehash: str, case: str, harness: str, model: str) -> str:
    """A run's folder name but its start: <plugin>-<codehash>-<case>-<harness>-<model, / as _>."""
    return f"{plugin}-{codehash}-{case}-{harness}-{model.replace('/', '_')}"


def finished(plugin: str, codehash: str, case: str, harness: str, model: str) -> int:
    """How many runs of this code, case, harness and model have a result.json."""
    return len(list(OUTPUTS.glob(f"{run_prefix(plugin, codehash, case, harness, model)}-{'[0-9]' * 8}T{'[0-9]' * 6}/result.json")))


def cpu() -> float:
    """CPU seconds this process and its ended children have used."""
    own, children = resource.getrusage(resource.RUSAGE_SELF), resource.getrusage(resource.RUSAGE_CHILDREN)
    return own.ru_utime + own.ru_stime + children.ru_utime + children.ru_stime


def described(failure: BaseException) -> str:
    return f"{type(failure).__name__}: {failure}" if str(failure) else type(failure).__name__


def finished_steps(timeline: list[dict[str, Any]], seconds: float) -> dict[str, Any]:
    """A failed harness's profile: the steps it reported finished before it failed (one under way when
    it failed is not among them, so its time is overhead)."""
    steps = [event["metrics"] for event in timeline if event["type"] == "step"]
    usage: dict[str, int] = {}
    for step in steps:
        accumulate_usage(usage, step["usage"])
    model_s, tools_s = sum(step["model_s"] for step in steps), sum(step["tools_s"] for step in steps)
    return {
        "duration_s": seconds,
        "model_s": model_s,
        "tools_s": tools_s,
        "overhead_s": max(0.0, seconds - model_s - tools_s),
        "ttft_s": None,
        "generation_s": None,
        "usage": usage,
        "cost": 0.0,
        "steps": steps,
    }


def cost(tokens: dict[str, int], prices: Prices) -> float:
    """USD for the tokens at the model's prices: cache reads and writes are within the input."""
    uncached = tokens["prompt_tokens"] - tokens["cached_tokens"] - tokens["cache_write_tokens"]
    if uncached < 0:
        raise ValueError(f"the run's cache reads and writes exceed its input tokens: {tokens}")
    return (uncached * prices.input + tokens["cached_tokens"] * prices.cached_input + tokens["cache_write_tokens"] * prices.cache_write + tokens["completion_tokens"] * prices.output) / 1e6


async def work(config: RunConfig, harness: str, model: str, workspace: Path, prompt: str, skill: tuple[str, str]) -> dict[str, Any]:
    """The harness given the prompt in its sandbox, its model calls through the proxy, timed: what it did,
    before it is put in the standard's terms."""
    route = config.openrouter
    with Proxy(route.base_url, route.provider, config.reasoning_effort, workspace.parent / "requests.jsonl", route.max_uploads, OUTPUTS / "upload-slots") as proxy:
        done = await harnessed(config, harness, model, workspace, prompt, skill, proxy.base_url)
    # A request OpenRouter refused (or the proxy did) fails the run, whatever the harness made of it.
    done["error"] = proxy.failure or done["error"]
    return done


async def harnessed(config: RunConfig, harness: str, model: str, workspace: Path, prompt: str, skill: tuple[str, str], base_url: str) -> dict[str, Any]:
    """``skill`` is the skill's name and its SKILL.md."""
    key = config.openrouter.api_key_env
    given = config.harness_options[Harness(harness)].given()
    options = {"model": model, "provider": "openrouter", "base_url": base_url, "api_key_env": key, "system_prompt": config.system_prompt, **given}
    command = ["node", str(HERE / "pi-runner/dist/index.js")] if harness == "pi" else [sys.executable, str(HERE / "harnesses.py"), harness]
    package = options.get("package")
    timeline: list[dict[str, Any]] = []
    messages: list[dict[str, Any]] = [{"role": "user", "content": prompt}]
    started = used = None
    result: RunnerResult | None = None
    version = None

    def stamped(event: dict[str, Any]) -> None:
        t = time.monotonic() - started
        if event["type"] != "delta":
            timeline.append({"t": t, **event})
        if event["type"] == "delta":
            # Streamed text and reasoning build up the turn's assistant message; one after a tool result starts the next.
            if messages[-1]["role"] != "assistant" or messages[-1]["tool_calls"]:
                messages.append({"role": "assistant", "t": t, "reasoning": "", "content": "", "tool_calls": []})
            messages[-1]["reasoning" if event["kind"] == "reasoning" else "content"] += event["text"]
        elif event["type"] == "tool":
            if messages[-1]["role"] != "assistant":
                messages.append({"role": "assistant", "t": t, "reasoning": "", "content": "", "tool_calls": []})
            call = {"id": event["id"], "type": "function", "function": {"name": event["name"], "arguments": event["arguments"]}}
            messages[-1]["tool_calls"].append(call)
            messages.append({"role": "tool", "t": t, "tool_call_id": event["id"], "name": event["name"], "content": event["output"], "is_error": event["is_error"]})

    try:
        with coding_environment(workspace, credentials={key}, npm_cache=npm_package_cache(OUTPUTS, package) if package else None) as (prefix, env):
            name, text = skill
            folder = Path(env["HOME"]) / given["skills"] / name
            folder.mkdir(parents=True)
            (folder / "SKILL.md").write_text(text, encoding="utf-8")
            runner = SubprocessRunner(harness, command, cwd=workspace, options=options, prefix=prefix, env=env, )
            started, used = time.monotonic(), cpu()
            try:
                result = await asyncio.wait_for(runner.run(workspace, prompt, stamped), config.timeout)
            finally:
                seconds, cpu_seconds = time.monotonic() - started, cpu() - used
        version = result.version
        if result.profile is None:
            raise RuntimeError(f"{harness}'s runner reports no profile, so the run cannot be profiled")
    except Exception as failure:
        if started is None:
            raise  # the harness never got its work: setup failed
        traceback.print_exc()
        timeout = isinstance(failure, TimeoutError)
        version = getattr(failure, "version", None) or version
        return {
            "seconds": seconds, "cpu_seconds": cpu_seconds, "profile": finished_steps(timeline, seconds), "timeline": timeline,
            "stop_reason": "timeout" if timeout else "error", "answer": "", "output": None, "refused": None,
            "error": f"timed out after {config.timeout:g} s" if timeout else described(failure), "version": version, "messages": messages,
        }
    output, refused, failure = plugins.read_answer(workspace) if result.error is None else (None, None, None)
    return {
        "seconds": seconds, "cpu_seconds": cpu_seconds, "profile": dict(result.profile), "timeline": timeline, "stop_reason": result.stop_reason,
        "answer": result.answer, "output": output, "refused": refused, "error": result.error or failure, "version": version, "messages": messages,
    }


def cases_of(plugin: str) -> plugins.Cases:
    """An old-layout plugin's cases.json, which must have cases."""
    cases = plugins.load_cases(plugin)
    if cases is None:
        raise ValueError(f"{plugin} has no tasks/{plugin}/cases.json: make it with make_cases.py")
    if cases.bug is not None:
        raise ValueError(f"{plugin} has no cases: {cases.bug}")
    return cases


def fresh(plugin: str, codehash: str, case: str, model: str, harness: str) -> tuple[Path, Path, str]:
    """A new run's folder, outputs/<plugin>-<codehash>-<case>-<harness>-<model>-<start>/, its workspace and its start."""
    started = datetime.now().strftime("%Y%m%dT%H%M%S")
    home = OUTPUTS / f"{run_prefix(plugin, codehash, case, harness, model)}-{started}"
    workspace = home / "workspace"
    workspace.mkdir(parents=True)
    return home, workspace.resolve(), started


def record(config: RunConfig, home: Path, done: dict[str, Any], judged: tuple[bool, str], **case: Any) -> Result:
    """The run's result, in the standard's terms, written with its transcript. ``case`` holds the fields
    the case gives: plugin, task, plugin_version, case, arguments, expected_outcome, expected, reference_error,
    prompt, skill_name, skill, use_case and verifier."""
    own = dict(done["profile"])
    reported = own.pop("reported", None)
    usage = normalize_usage(own["usage"])
    tokens = {name: usage.get(name, 0) for name in TOKENS}
    steps = own["steps"]
    result = Result(
        harness=config.harness.value, model=config.model.value, correct=judged[0], verdict=judged[1],
        latency_seconds=done["seconds"], model_seconds=own["model_s"], tools_seconds=own["tools_s"],
        overhead_seconds=max(0.0, done["seconds"] - own["model_s"] - own["tools_s"]),
        input_tokens=tokens["prompt_tokens"], output_tokens=tokens["completion_tokens"], cost=cost(tokens, config.prices[config.model]),
        cached_input_tokens=tokens["cached_tokens"], cache_write_tokens=tokens["cache_write_tokens"], reasoning_tokens=tokens["reasoning_tokens"],
        ttft_seconds=own["ttft_s"], generation_seconds=own["generation_s"], cpu_seconds=done["cpu_seconds"],
        steps=len(steps), model_calls=sum(len(step["model_calls"]) for step in steps), tool_calls=sum(len(step["tool_calls"]) for step in steps),
        stop_reason=done["stop_reason"], harness_version=done["version"], answer=done["answer"], output=done["output"], refused=done["refused"],
        error=done["error"], profile=own, reported=reported, timeline=done["timeline"], system_prompt=config.system_prompt,
        timeout_seconds=config.timeout, prices=vars(config.prices[config.model]), harness_options=config.harness_options[config.harness].given(), **case,
    )
    (home / "transcript.json").write_text(json.dumps(done["messages"], indent=2) + "\n", encoding="utf-8")
    write_output(str(home / "result.json"), result)
    return result


def run_case(config: RunConfig, codehash: str, manifest: plugins.PluginManifest, cases: plugins.Cases, case_id: str) -> Result:
    """An old-layout case, worked once against the reference this run pins; its result, judged."""
    arguments, refusal = cases.case(case_id)
    task = manifest.task(cases.task)
    reference, rejection = asyncio.run(plugins.pin(manifest, plugins.reference_tool(task), arguments, refusal, config.timeout))
    home, workspace, started = fresh(cases.plugin, codehash, case_id, config.model.value, config.harness.value)
    skill = plugins.render_skill(task, cases, case_id)
    prompt = config.user_message.format(skill=task.id)
    done = asyncio.run(work(config, config.harness.value, config.model.value, workspace, prompt, (task.id, skill)))
    judged = (False, done["error"]) if done["error"] is not None else plugins.judge(manifest, task, arguments, refusal is not None, reference, workspace)
    return record(
        config, home, done, judged, plugin=cases.plugin, codehash=codehash, started_at=started, task=task.id, plugin_version=manifest.version, case=case_id, arguments=arguments,
        expected_outcome="refuse" if refusal else "answer", expected=reference, reference_error=rejection, prompt=prompt, skill_name=task.id, skill=skill,
        use_case=case_id, verifier="verifier/",
    )


def run_use_case(config: RunConfig, codehash: str, case: plugins.UseCase) -> Result:
    """A skill-layout case, worked once: the skill installed, the case's prompt sent verbatim, and the
    case's standalone verifier file judging the workspace against its EXPECTED. Nothing of plugin/ is read."""
    verifier = plugins.load_verifier(plugins.TASKS / case.plugin / case.verifier)
    home, workspace, started = fresh(case.plugin, codehash, case.id, config.model.value, config.harness.value)
    skill = case.skill.read_text(encoding="utf-8")
    done = asyncio.run(work(config, config.harness.value, config.model.value, workspace, case.prompt, (case.skill.parent.name, skill)))
    judged = (False, done["error"]) if done["error"] is not None else plugins.run_check(verifier, workspace)
    return record(
        config, home, done, judged, plugin=case.plugin, codehash=codehash, started_at=started, task=case.skill.parent.name, plugin_version=None, case=case.id, arguments=None,
        expected_outcome="refuse" if verifier.EXPECTED is None else "answer", expected=verifier.EXPECTED, reference_error=None, prompt=case.prompt,
        skill_name=case.skill.parent.name, skill=skill, use_case=f"use-cases/{case.id}.json", verifier=str(case.verifier),
    )


def main(config: RunConfig) -> int:
    for name in ("task", "harness", "model"):
        if getattr(config, name) is None:
            raise ValueError(f"{name}= is required: one run is one task, one harness and one model")
    if config.harness not in config.harness_options:
        raise ValueError(f"harness_options has no {config.harness.value}")
    if config.model not in config.prices:
        raise ValueError(f"prices has no {config.model.value}")
    if not os.environ.get(config.openrouter.api_key_env):
        raise ValueError(f"{config.openrouter.api_key_env} is not set: run through run.sh, which loads .env")
    package = config.harness_options[config.harness].package
    if package is not None and not npm_package_cache(OUTPUTS, package).is_dir():
        raise FileNotFoundError(f"{package} was not fetched: run install.sh")
    plugins.isolate()
    moved = plugins.moved(config.task)
    if moved:
        use_cases = {case.id: case for case in plugins.use_cases(config.task)}
        if not use_cases:
            raise ValueError(f"{config.task} has no use cases in tasks/{config.task}/use-cases/")
        for case in use_cases.values():
            plugins.load_verifier(plugins.TASKS / case.plugin / case.verifier)
        ids = list(use_cases)
    else:
        cases = cases_of(config.task)
        ids = cases.ids()
    codehash = plugins.codehash(config.task)
    todo = []
    for case_id in ids:
        done = finished(config.task, codehash, case_id, config.harness.value, config.model.value)
        todo += [case_id] * max(0, config.repeats - done)
        if done:
            print(f"{config.harness.value} · {config.model.value} · {case_id}: {done} finished run(s) of code {codehash}, {config.repeats} wanted")
    if not todo:
        return 0
    errors = 0

    def report(result: Result) -> None:
        nonlocal errors
        errors += result.error is not None
        print(
            f"{config.harness.value} · {config.model.value} · {result.case}: {'right' if result.correct else 'wrong'} · {result.latency_seconds:.1f}s · ${result.cost:.4f}"
            + ("" if result.correct else f" · {result.verdict}"),
            flush=True,
        )

    if moved:
        # A self-contained task: nothing of the plugin is readied or read.
        for case_id in todo:
            report(run_use_case(config, codehash, use_cases[case_id]))
    else:
        with plugins.prepared_plugin(config.task, config.sync_timeout) as root:
            manifest = plugins.load_manifest(root)
            for case_id in todo:
                report(run_case(config, codehash, manifest, cases, case_id))
    return 1 if errors else 0


def prepare(config: RunConfig) -> int:
    """install.sh: fetch every harness's pinned npx package."""
    for package in sorted({options.package for options in config.harness_options.values()} - {None}):
        fetch_npm(package, npm_package_cache(OUTPUTS, package))
    return 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["prepare"]:
        sys.exit(prepare(load_config(RunConfig, [str(HERE / "config.yaml"), *sys.argv[2:]])))
    sys.exit(main(load_config(RunConfig, [str(HERE / "config.yaml"), *sys.argv[1:]])))
