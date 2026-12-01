"""One run: one task, one harness and one model, judged by each use case's verifier.

    ./run.sh run task=bill-split harness=pi model=deepseek/deepseek-v4-flash-0731

Each case runs in a folder of its own, outputs/<plugin>-<codehash>-<case>-<harness>-<model>-<start>/, laid
out as :class:`RunFolder`: result.json, transcript.json (the trace, our normalized view of raw/), workspace/
(what the harness wrote, its working directory) and raw/, the ground truth: every model request and its
response as they crossed the proxy (proxy.py), and the harness's own records, byte for byte (harnesses.py).
The harness gets the config's system prompt, the use case's prompt
verbatim and the task's SKILL.md, installed in the folder of its private home it reads skills from; the
use case's verifier file judges the workspace against its stored EXPECTED. A run reads only tasks/<plugin>/
(plugins.task_folder refuses any other folder), never the student's submission. A run makes only the runs `repeats` still needs of this code
(plugins.codehash), case, harness and model, so running again resumes. Every harness reaches OpenRouter
through proxy.py, which gives every model call the config's one provider, reasoning effort and output token ceiling.
It reaches no other network but the hosts its use case lists, through plugins.egress.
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
import shutil
from datetime import datetime
import sys
import tempfile
import time
import traceback
from collections.abc import Callable
from enum import Enum
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from omegaconf import MISSING
from slimconfig import Config, Layout, Output, Workspace, load_config
from slimconfig.layouts import close_layout, open_layout

import plugins
from harnesses import RunnerResult, SubprocessRunner, coding_environment, fetch_npm, npm_package_cache
from profiler import accumulate_usage, normalize_usage
from proxy import Proxy

HERE = Path(__file__).resolve().parent
OUTPUTS = plugins.ROOT / "outputs"
# The hosts fetching the harnesses' npx packages reaches (prepare).
NPM_HOSTS = ("registry.npmjs.org",)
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
    # Seconds the harness may take before the run fails.
    timeout: float = MISSING
    openrouter: OpenRouter = field(default_factory=OpenRouter)
    # The reasoning effort every model call requests, whatever the harness (proxy.py sets it).
    reasoning_effort: str = MISSING
    # The most output tokens every model call may take, whatever the harness (proxy.py sets it).
    max_output_tokens: int = MISSING
    prices: dict[Model, Prices] = MISSING
    # The system prompt every harness is given.
    system_prompt: str = MISSING
    # Each harness's runner options (every runner also gets the model and its route to OpenRouter).
    harness_options: dict[Harness, HarnessOptions] = MISSING


@dataclass
class Result(Output):
    harness: str
    model: str
    plugin: str
    # The run's folder name, part by part: plugin, codehash (plugins.codehash), case, harness, model and the
    # local time it started to the microsecond, YYYYMMDDTHHMMSSffffff, so runs started at once get folders of their own.
    codehash: str
    started_at: str
    # The task (a skill-layout task's skill), the plugin's version and the case's input: a skill-layout
    # task is self-contained, so it has no plugin version or input of the plugin's (null).
    task: str
    plugin_version: str | None
    case: str
    arguments: dict[str, Any] | None
    # answer or refuse: the right outcome of the case; whether the harness's was right, and what the verifier's
    # check(workspace) returned, verbatim (null when the run failed before check could run).
    expected_outcome: str
    correct: bool
    check: dict[str, Any] | None
    # What the workspace holds at the end, each file in exactly one group: given (each input file the case
    # shipped: unchanged, changed or removed), judged (the files EXPECTED names, that check reads) and other
    # (everything else the harness left). The workspace itself is kept as the harness left it.
    workspace: dict[str, Any]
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
    # The right answer: the use case's EXPECTED (null for a case to decline); and, in a run made before
    # tasks were self-contained, the reference's rejection of a case to refuse.
    expected: dict[str, Any] | None
    reference_error: str | None
    # The harness's standard profile, and what it reports of itself (its cost, its own clock).
    profile: dict[str, Any]
    reported: dict[str, Any] | None
    # Every progress event but streamed text, stamped with seconds since the harness got its work.
    timeline: list[dict[str, Any]]
    # The run's input beyond the case: the system prompt, as configured and as the harness sent it to the
    # model in the run's first request (null when it made none), and the tools that request offered; the
    # prompt it gave the harness's runner (the runner's own wrapping of it is the timeline's prompt event), the
    # skill's name and the SKILL.md it got, the use case, what judged the answer (the case's verifier file,
    # relative to the task's folder), its timeout, every model call's output token ceiling, the model's prices and the
    # harness's options.
    system_prompt: dict[str, str | None]
    tools: list[dict[str, Any]]
    prompt: str
    skill_name: str
    skill: str
    use_case: str
    verifier: str
    timeout_seconds: float
    max_output_tokens: int
    prices: dict[str, float]
    harness_options: dict[str, str]


@dataclass
class Transcript(Output):
    """The run's trace, one entry per message: ``user`` (the case's prompt), ``assistant`` (one per model call:
    its ``reasoning``, ``content`` and ``tool_calls``), ``tool`` (a call's result), and what the harness did
    besides: ``injected`` (a user, system or developer turn the harness added, its ``source``), ``error`` and
    ``retry`` (a failed model or API request, and one tried again) and ``compaction`` (the context compacted
    or summarized). Each has ``t``, seconds since the harness got its work, and a subagent's its ``parent``,
    the id of the tool call that started it."""

    messages: list[dict[str, Any]]


@dataclass
class RunFolder(Layout):
    result: Result
    transcript: Transcript
    workspace: Workspace
    # The ground truth, byte for byte: the proxy's requests and responses, and the harness's own records.
    # A Workspace, as what it holds is the harnesses' formats, not the run's records.
    raw: Workspace


def run_prefix(plugin: str, codehash: str, case: str, harness: str, model: str) -> str:
    """A run's folder name but its start: <plugin>-<codehash>-<case>-<harness>-<model, / as _>."""
    return f"{plugin}-{codehash}-{case}-{harness}-{model.replace('/', '_')}"


def finished(plugin: str, codehash: str, case: str, harness: str, model: str) -> int:
    """How many runs of this code, case, harness and model have a result.json."""
    # Runs started before folders named their start's microseconds end at its seconds.
    prefix = run_prefix(plugin, codehash, case, harness, model)
    return sum(len(list(OUTPUTS.glob(f"{prefix}-{'[0-9]' * 8}T{'[0-9]' * digits}/result.json"))) for digits in (6, 12))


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


async def work(config: RunConfig, harness: str, model: str, folder: RunFolder, prompt: str, skill: tuple[str, str, Path], hosts: tuple[str, ...], pythons: tuple[Path, ...]) -> dict[str, Any]:
    """The harness given the prompt in its sandbox, its model calls through the proxy and the internet
    only at the case's ``hosts`` (plugins.egress), timed: what it did, before it is put in the standard's terms."""
    route = config.openrouter
    with (
        Proxy(route.base_url, route.provider, config.reasoning_effort, config.max_output_tokens, folder.raw / "model", route.max_uploads, OUTPUTS / "upload-slots") as proxy,
        plugins.egress(hosts) as egress,
    ):
        done = await harnessed(config, harness, model, folder, prompt, skill, proxy.base_url, f"http://127.0.0.1:{egress}", pythons)
    # A request OpenRouter refused (or the proxy did) fails the run, whatever the harness made of it.
    done["error"] = proxy.failure or done["error"]
    done["sent"] = proxy.sent
    # The turns the harness injected, as its requests carried them (the prompt it was handed is the case's).
    if proxy.requests:
        handed = next(event["text"] for event in done["timeline"] if event["type"] == "prompt")
        for turn in proxy.injected(handed):
            done["messages"].append({"role": "injected", "t": turn["at"] - done["wall"], "content": turn["text"], "source": turn["source"]})
    # Entries reported after the fact join the others in the order they happened.
    done["messages"].sort(key=lambda message: message["t"])
    done["timeline"].sort(key=lambda event: event["t"])
    return done


def transcript_builder(prompt: str) -> tuple[list[dict[str, Any]], Callable[[dict[str, Any], float], None]]:
    """The run's transcript (:class:`Transcript`), and what adds each progress event to it at ``t``.

    A ``call`` event opens the assistant message of a model call, to which its ``delta`` and ``tool`` events
    belong (a subagent's, those with its ``parent``, to its own); a tool's result follows it. A ``note`` is an
    entry of its own kind."""
    messages: list[dict[str, Any]] = [{"role": "user", "t": 0.0, "content": prompt}]
    current: dict[str | None, dict[str, Any]] = {}

    def add(event: dict[str, Any], t: float) -> None:
        kind, parent = event["type"], event.get("parent")
        nested = {} if parent is None else {"parent": parent}
        if kind == "call":
            current[parent] = {"role": "assistant", "t": t, "reasoning": "", "content": "", "tool_calls": [], **nested}
            messages.append(current[parent])
        elif kind == "note":
            source = {"source": event["source"]} if "source" in event else {}
            messages.append({"role": event["kind"], "t": t, "content": event["text"], **source, **nested})
        elif kind in {"delta", "tool"}:
            if parent not in current:
                raise RuntimeError(f"the runner sent a {kind} event before any call event" + (f" of subagent {parent}" if parent else ""))
            message = current[parent]
            if kind == "delta":
                message["reasoning" if event["kind"] == "reasoning" else "content"] += event["text"]
                return
            message["tool_calls"].append({"id": event["id"], "type": "function", "function": {"name": event["name"], "arguments": event["arguments"]}})
            exit_code = {"exit_code": event["exit_code"]} if "exit_code" in event else {}
            messages.append({"role": "tool", "t": t, "tool_call_id": event["id"], "name": event["name"], "content": event["output"], "is_error": event["is_error"], **exit_code, **nested})

    return messages, add


async def harnessed(config: RunConfig, harness: str, model: str, folder: RunFolder, prompt: str, skill: tuple[str, str, Path], base_url: str, egress: str, pythons: tuple[Path, ...]) -> dict[str, Any]:
    """``skill`` is the skill's name, its SKILL.md and its folder, whose other files (its resources) are installed
    beside it; ``pythons``, the installs of the case's prepared environment's Python, which the harness reads."""
    workspace, raw = folder.workspace.resolve(), folder.raw.resolve()
    key = config.openrouter.api_key_env
    given = config.harness_options[Harness(harness)].given()
    options = {"model": model, "provider": "openrouter", "base_url": base_url, "api_key_env": key, "system_prompt": config.system_prompt, "raw": str(raw / harness), **given}
    (raw / harness).mkdir()
    command = ["node", str(HERE / "pi-runner/dist/index.js")] if harness == "pi" else [sys.executable, str(HERE / "harnesses.py"), harness]
    package = options.get("package")
    timeline: list[dict[str, Any]] = []
    messages, add = transcript_builder(prompt)
    started = wall = used = None
    result: RunnerResult | None = None
    version = None

    def stamped(event: dict[str, Any]) -> None:
        # An event a runner reports after the fact, from the harness's own record, carries when it happened (``at``).
        t = time.monotonic() - started if "at" not in event else event["at"] - wall
        if event["type"] != "delta":
            timeline.append({"t": t, **event})
        add(event, t)

    try:
        with coding_environment(workspace, credentials={key}, egress=egress, reads=pythons, npm_cache=npm_package_cache(OUTPUTS, package) if package else None, raw=raw) as (prefix, env):
            name, text, source = skill
            installed = Path(env["HOME"]) / given["skills"] / name
            installed.mkdir(parents=True)
            (installed / "SKILL.md").write_text(text, encoding="utf-8")
            for resource in sorted(source.iterdir()):
                if resource.is_file() and resource.name != "SKILL.md":
                    (installed / resource.name).write_bytes(resource.read_bytes())
            runner = SubprocessRunner(harness, command, cwd=workspace, options=options, prefix=prefix, env=env, )
            started, wall, used = time.monotonic(), time.time(), cpu()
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
            "error": f"timed out after {config.timeout:g} s" if timeout else described(failure), "version": version, "messages": messages, "wall": wall,
        }
    output, refused, failure = plugins.read_answer(workspace) if result.error is None else (None, None, None)
    return {
        "seconds": seconds, "cpu_seconds": cpu_seconds, "profile": dict(result.profile), "timeline": timeline, "stop_reason": result.stop_reason,
        "answer": result.answer, "output": output, "refused": refused, "error": result.error or failure, "version": version, "messages": messages, "wall": wall,
    }



def fresh(plugin: str, codehash: str, case: str, model: str, harness: str) -> tuple[Path, RunFolder, str]:
    """A new run's folder, outputs/<plugin>-<codehash>-<case>-<harness>-<model>-<start>/, its layout (its
    folders made) and its start."""
    started = datetime.now().strftime("%Y%m%dT%H%M%S%f")
    home = OUTPUTS / f"{run_prefix(plugin, codehash, case, harness, model)}-{started}"
    home.mkdir(parents=True)
    return home, open_layout(str(home), RunFolder), started


def record(config: RunConfig, home: Path, folder: RunFolder, done: dict[str, Any], check: dict[str, Any] | None, **case: Any) -> Result:
    """The run's result, in the standard's terms, written with its transcript. ``case`` holds the fields
    the case gives: plugin, task, plugin_version, case, arguments, expected_outcome, expected, reference_error,
    prompt, skill_name, skill, use_case and verifier."""
    own = dict(done["profile"])
    reported = own.pop("reported", None)
    usage = normalize_usage(own["usage"])
    tokens = {name: usage.get(name, 0) for name in TOKENS}
    steps = own["steps"]
    result = Result(
        harness=config.harness.value, model=config.model.value, correct=check is not None and check["correct"], check=check,
        latency_seconds=done["seconds"], model_seconds=own["model_s"], tools_seconds=own["tools_s"],
        overhead_seconds=max(0.0, done["seconds"] - own["model_s"] - own["tools_s"]),
        input_tokens=tokens["prompt_tokens"], output_tokens=tokens["completion_tokens"], cost=cost(tokens, config.prices[config.model]),
        cached_input_tokens=tokens["cached_tokens"], cache_write_tokens=tokens["cache_write_tokens"], reasoning_tokens=tokens["reasoning_tokens"],
        ttft_seconds=own["ttft_s"], generation_seconds=own["generation_s"], cpu_seconds=done["cpu_seconds"],
        steps=len(steps), model_calls=sum(len(step["model_calls"]) for step in steps), tool_calls=sum(len(step["tool_calls"]) for step in steps),
        stop_reason=done["stop_reason"], harness_version=done["version"], answer=done["answer"], output=done["output"], refused=done["refused"],
        error=done["error"], profile=own, reported=reported, timeline=done["timeline"],
        system_prompt={"configured": config.system_prompt, "sent": None if done["sent"] is None else done["sent"]["system"]},
        tools=[] if done["sent"] is None else done["sent"]["tools"],
        timeout_seconds=config.timeout, max_output_tokens=config.max_output_tokens, prices=vars(config.prices[config.model]), harness_options=config.harness_options[config.harness].given(), **case,
    )
    folder.result, folder.transcript = result, Transcript(done["messages"])
    close_layout(str(home), folder)
    return result



def case_env(case: plugins.UseCase) -> str | None:
    """The workspace folder of the case's prepared environment (use-cases/files/NNN.env.json), a uv project among its files, or None."""
    sidecar = plugins.TASKS / case.plugin / "use-cases" / "files" / f"{case.id}.env.json"
    if not sidecar.is_file():
        return None
    value = json.loads(sidecar.read_text(encoding="utf-8"))
    project = value.get("project") if isinstance(value, dict) and set(value) == {"project"} else None
    names = {name for name, _ in case.files}
    if not isinstance(project, str) or Path(project).is_absolute() or ".." in Path(project).parts or not {(Path(project) / name).as_posix() for name in ("pyproject.toml", "uv.lock")} <= names:
        raise ValueError(f"{sidecar} must be {{\"project\": <a folder of the case's files holding pyproject.toml and uv.lock>}}")
    return project


def workspace_record(case: plugins.UseCase, expected: Any, workspace: Path) -> dict[str, Any]:
    """The workspace's files at the end, each in one group: given, judged or other (Result.workspace)."""
    given = {}
    for name, stored in case.files:
        path = workspace / name
        given[name] = "removed" if not path.is_file() else "unchanged" if path.read_bytes() == (plugins.TASKS / case.plugin / stored).read_bytes() else "changed"
    named = expected if isinstance(expected, dict) and "answer.json" in expected else {"answer.json": expected}
    judged = sorted(name for name, content in named.items() if content is not None and name not in given)
    project = case_env(case)
    left = sorted(str(path.relative_to(workspace)) for path in workspace.rglob("*") if path.is_file())
    other = [name for name in left if name not in given and name not in judged and not (project is not None and name.startswith(f"{project}/.venv/"))]
    return {"given": given, "judged": judged, "other": other}


def run_use_case(config: RunConfig, codehash: str, case: plugins.UseCase) -> Result:
    """A use case, worked once: the skill installed, the case's prompt sent verbatim, and the case's
    standalone verifier file judging the workspace against its EXPECTED."""
    verifier = plugins.load_verifier(plugins.TASKS / case.plugin / case.verifier)
    home, folder, started = fresh(case.plugin, codehash, case.id, config.model.value, config.harness.value)
    workspace = folder.workspace.resolve()
    # The case's inputs: the files its workspace starts with, each with its stored modification time if any.
    times_file = plugins.TASKS / case.plugin / "use-cases" / "files" / f"{case.id}.mtimes.json"
    times = json.loads(times_file.read_text(encoding="utf-8")) if times_file.is_file() else {}
    for name, stored in case.files:
        (workspace / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(plugins.TASKS / case.plugin / stored, workspace / name)
        if name in times:
            os.utime(workspace / name, (times[name], times[name]))
    # The case's prepared environment, built offline before the harness starts, off its clock; the harness
    # reads the Python install its .venv runs on.
    pythons: tuple[Path, ...] = ()
    if (project := case_env(case)) is not None:
        plugins.env_sync(workspace / project, offline=True)
        lines = (workspace / project / ".venv" / "pyvenv.cfg").read_text(encoding="utf-8").splitlines()
        pythons = (Path(next(line.partition("=")[2].strip() for line in lines if line.partition("=")[0].strip() == "home")).resolve().parent,)
    skill = case.skill.read_text(encoding="utf-8")
    done = asyncio.run(work(config, config.harness.value, config.model.value, folder, case.prompt, (case.skill.parent.name, skill, case.skill.parent), case.hosts, pythons))
    check = None if done["error"] is not None else plugins.run_check(verifier, workspace)
    return record(
        config, home, folder, done, check, plugin=case.plugin, codehash=codehash, started_at=started, task=case.skill.parent.name, plugin_version=None, case=case.id, arguments=None,
        expected_outcome="refuse" if verifier.EXPECTED is None else "answer", expected=verifier.EXPECTED, reference_error=None, prompt=case.prompt,
        workspace=workspace_record(case, verifier.EXPECTED, workspace),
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
    use_cases = {case.id: case for case in plugins.use_cases(config.task)}
    if not use_cases:
        raise ValueError(f"{config.task} has no use cases in tasks/{config.task}/use-cases/")
    for case in use_cases.values():
        plugins.load_verifier(plugins.TASKS / case.plugin / case.verifier)
        # A harness skips a skill whose frontmatter it cannot parse, and harnesses parse differently.
        plugins.skill_frontmatter(case.skill.read_text(encoding="utf-8"))
    ids = list(use_cases)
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
            + ("" if result.correct else f" · {result.error if result.check is None else result.check['reason']}"),
            flush=True,
        )

    for case_id in todo:
        report(run_use_case(config, codehash, use_cases[case_id]))
    return 1 if errors else 0


def prepare(config: RunConfig) -> int:
    """install.sh: fetch every harness's pinned npx package, and every case's prepared environment's packages
    into plugins.ENV_CACHE, from a copy of its project, so a run builds it offline."""
    with plugins.egress(NPM_HOSTS) as egress:
        for package in sorted({options.package for options in config.harness_options.values()} - {None}):
            fetch_npm(package, npm_package_cache(OUTPUTS, package), f"http://127.0.0.1:{egress}")
    for task in sorted({path.parents[2].name for path in plugins.TASKS.glob("*/use-cases/files/*.env.json")}):
        for case in plugins.use_cases(task):
            if (project := case_env(case)) is None:
                continue
            print(f"fetching the environment of {task} case {case.id}")
            with tempfile.TemporaryDirectory() as scratch:
                for name, stored in case.files:
                    if project == "." or Path(name).is_relative_to(project):
                        (Path(scratch) / name).parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(plugins.TASKS / task / stored, Path(scratch) / name)
                plugins.env_sync(Path(scratch) / project, offline=False)
    return 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["prepare"]:
        sys.exit(prepare(load_config(RunConfig, [str(HERE / "config.yaml"), *sys.argv[2:]])))
    sys.exit(main(load_config(RunConfig, [str(HERE / "config.yaml"), *sys.argv[1:]])))
