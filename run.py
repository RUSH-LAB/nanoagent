"""The benchmark: every task × model × harness in config.yaml, each judged by the plugin's own verifier.

    uv run python run.py                                   # everything config.yaml names
    uv run python run.py 'tasks=[bill-split]' 'harnesses=[pi]' 'models=[deepseek/deepseek-v4-flash-0731]'

A task is a plugin in tasks/ with a cases file, cases/<plugin>.json (made by make_cases.py); `tasks:
[]` runs every one. Each case is pinned once, by the plugin's own reference tool, into
outputs/<task>/<case>/pinned.json, and every harness and model is judged against that one answer. Each
run is this script again in a process of its own (`run.py one <task> <case> <model> <harness>`), in a
process group killed whole once it ends or passes its deadline, writing outputs/<task>/<case>/<model>/<harness>/:
result.json, transcript.json, run.log and workspace/ (what the harness wrote). Up to `parallel` run at
once, round-robin by task. A run with a result.json is skipped, so running again resumes. At the end
one line per harness and model sums the runs up, also written to outputs/summary.json.

Setup that fails (the plugin's environment, the reference, launching the harness) fails the run with
no result. Once the harness has its work, the run always has a result: a harness that fails, for any
reason (its provider refusing a request, its runner crashing, the timeout), is recorded wrong with its
`error`, its latency and whatever it measured before it failed.

The figures, measured alike for every harness:
  * latency: this process's clock, from giving the harness its work to having its answer.
  * model time: the time a model call is in flight; tool time: the time at least one tool runs, so tools
    running together count once; overhead: the rest. From the harness's standard profile (profiler.py),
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
import signal
import subprocess
import sys
import time
import traceback
from enum import Enum
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from omegaconf import MISSING
from slimconfig import Config, Output, build_output, load_config, load_output, output_schema, write_output

import plugins
from harnesses import RunnerResult, SubprocessRunner, coding_environment, fetch_npm, npm_package_cache
from profiler import accumulate_usage, normalize_usage

ROOT = Path(__file__).resolve().parent
CASES = ROOT / "cases"
OUTPUTS = ROOT / "outputs"
# What a run may take beyond its timeouts: starting Python, the verifier and writing its result.
SLACK = 60.0 + plugins.VERIFIER_TIMEOUT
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
    its pinned npx package, its own sandbox mode, its tools and its reasoning effort."""

    package: str | None = None
    sandbox: str | None = None
    tools: str | None = None
    thinking_level: str | None = None

    def given(self) -> dict[str, str]:
        return {name: value for name, value in vars(self).items() if value is not None}


@dataclass
class OpenRouter(Config):
    """Where every harness reaches its model: OpenRouter's API root, and the variable holding its key
    (so the key is never in a config)."""

    base_url: str = MISSING
    api_key_env: str = MISSING


@dataclass
class Prices(Config):
    """USD per million tokens: input sent uncached, read from the provider's cache, written to it, and output."""

    input: float = MISSING
    cached_input: float = MISSING
    cache_write: float = MISSING
    output: float = MISSING


@dataclass
class RunConfig(Config):
    # Plugins in tasks/ with a cases file; empty runs every one.
    tasks: list[str] = MISSING
    models: list[Model] = MISSING
    harnesses: list[Harness] = MISSING
    parallel: int = MISSING
    # Seconds the harness, and the reference tool, may take before the run fails; and setup's seconds,
    # off the clock: fetching a harness's pinned npx package, readying the plugin's Python environment.
    timeout: float = MISSING
    npm_timeout: float = MISSING
    sync_timeout: float = MISSING
    openrouter: OpenRouter = field(default_factory=OpenRouter)
    prices: dict[Model, Prices] = MISSING
    # The coding agent's prompt, with {description}, {context}, {arguments}, {input_schema},
    # {output_schema} and {workspace} filled in for the case.
    prompt: str = MISSING
    # Each harness's runner options (every runner also gets the model and its route to OpenRouter).
    harness_options: dict[Harness, HarnessOptions] = MISSING


@dataclass
class Pinned(Output):
    """A case's right answer, pinned once for every harness: the reference tool's answer, or for a case
    to refuse its rejection."""

    case: str
    reference: dict[str, Any] | None
    reference_error: str | None


@dataclass
class Result(Output):
    harness: str
    model: str
    plugin: str
    task: str
    plugin_version: str
    case: str
    arguments: dict[str, Any]
    # answer or refuse: the right outcome of the case; whether the harness's was right, and the verifier's word.
    expected: str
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
    reference: dict[str, Any] | None
    # The harness's standard profile, and what it reports of itself (its cost, its own clock).
    profile: dict[str, Any]
    reported: dict[str, Any] | None
    # Every progress event but streamed text, stamped with seconds since the harness got its work.
    timeline: list[dict[str, Any]]


def folder_of(plugin: str, case: str, model: str | None = None, harness: str | None = None) -> Path:
    path = OUTPUTS / plugin / case
    return path if model is None else path / model.replace("/", "_") / harness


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


async def work(config: RunConfig, harness: str, model: str, workspace: Path, prompt: str) -> dict[str, Any]:
    """The harness given the prompt in its sandbox, timed: what it did, before it is put in the standard's terms."""
    key = config.openrouter.api_key_env
    options = {"model": model, "provider": "openrouter", "base_url": config.openrouter.base_url, "api_key_env": key, **config.harness_options[Harness(harness)].given()}
    command = ["node", str(ROOT / "pi-runner/dist/index.js")] if harness == "pi" else [sys.executable, str(ROOT / "harnesses.py"), harness]
    package = options.get("package")
    timeline: list[dict[str, Any]] = []
    messages: list[dict[str, Any]] = [{"role": "user", "content": prompt}]
    started = used = None
    result: RunnerResult | None = None
    version = None

    def stamped(event: dict[str, Any]) -> None:
        if event["type"] != "delta":
            timeline.append({"t": time.monotonic() - started, **event})
        if event["type"] == "tool":
            call = {"id": event["id"], "type": "function", "function": {"name": event["name"], "arguments": event["arguments"]}}
            messages.extend([{"role": "assistant", "content": "", "tool_calls": [call]}, {"role": "tool", "tool_call_id": event["id"], "content": event["output"]}])

    try:
        with coding_environment(workspace, credentials={key}, npm_cache=npm_package_cache(OUTPUTS, package) if package else None) as (prefix, env):
            runner = SubprocessRunner(harness, command, cwd=workspace, options=options, prefix=prefix, env=env, own_group=False)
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
    messages.append({"role": "assistant", "content": result.answer})
    return {
        "seconds": seconds, "cpu_seconds": cpu_seconds, "profile": dict(result.profile), "timeline": timeline, "stop_reason": result.stop_reason,
        "answer": result.answer, "output": output, "refused": refused, "error": result.error or failure, "version": version, "messages": messages,
    }


def judge(manifest: plugins.PluginManifest, task: plugins.TaskDefinition, arguments: dict[str, Any], done: dict[str, Any], reference: dict[str, Any] | None, refuse: bool, workspace: Path) -> tuple[bool, str]:
    """Whether the harness's outcome was right, and why."""
    if done["error"] is not None:
        return False, done["error"]
    if refuse:
        return (True, f"refused: {done['refused']}") if done["refused"] else (False, "did not refuse a case to refuse")
    if done["refused"]:
        return False, f"refused a case to answer: {done['refused']}"
    if done["output"] is None:
        return False, "did not submit an answer"
    try:
        build_output(done["output"], task.output_type)
    except (TypeError, ValueError) as error:
        return False, f"invalid answer: {error}"
    verdict = plugins.verify_task(manifest, task.id, arguments, done["output"], reference, workspace)
    return verdict["valid"], verdict["message"]


def one(config: RunConfig, plugin: str, case_id: str, model: str, harness: str) -> int:
    """One run: the harness on the model works one pinned case once; its result, judged."""
    cases = load_output(str(CASES / f"{plugin}.json"), plugins.Cases)
    arguments, refusal = cases.case(case_id)
    pinned = load_output(str(folder_of(plugin, case_id) / "pinned.json"), Pinned)
    home = folder_of(plugin, case_id, model, harness)
    workspace = home / "workspace"
    workspace.mkdir()
    workspace = workspace.resolve()
    plugins.isolate()
    with plugins.prepared_plugin(plugin, config.sync_timeout) as root:
        manifest = plugins.load_manifest(root)
        task = manifest.task(cases.task)
        prompt = config.prompt.format(
            description=task.description,
            context=cases.context.strip(),
            arguments=json.dumps(arguments, indent=2),
            input_schema=json.dumps(output_schema(task.input_type), indent=2),
            output_schema=json.dumps(output_schema(task.output_type), indent=2),
            workspace=workspace,
        )
        done = asyncio.run(work(config, harness, model, workspace, prompt))
        correct, verdict = judge(manifest, task, arguments, done, pinned.reference, refusal is not None, workspace)
    own = dict(done["profile"])
    reported = own.pop("reported", None)
    usage = normalize_usage(own["usage"])
    tokens = {name: usage.get(name, 0) for name in TOKENS}
    steps = own["steps"]
    result = Result(
        harness=harness, model=model, plugin=plugin, task=task.id, plugin_version=manifest.version, case=case_id, arguments=arguments,
        expected="refuse" if refusal else "answer", correct=correct, verdict=verdict,
        latency_seconds=done["seconds"], model_seconds=own["model_s"], tools_seconds=own["tools_s"],
        overhead_seconds=max(0.0, done["seconds"] - own["model_s"] - own["tools_s"]),
        input_tokens=tokens["prompt_tokens"], output_tokens=tokens["completion_tokens"], cost=cost(tokens, config.prices[Model(model)]),
        cached_input_tokens=tokens["cached_tokens"], cache_write_tokens=tokens["cache_write_tokens"], reasoning_tokens=tokens["reasoning_tokens"],
        ttft_seconds=own["ttft_s"], generation_seconds=own["generation_s"], cpu_seconds=done["cpu_seconds"],
        steps=len(steps), model_calls=sum(len(step["model_calls"]) for step in steps), tool_calls=sum(len(step["tool_calls"]) for step in steps),
        stop_reason=done["stop_reason"], harness_version=done["version"], answer=done["answer"], output=done["output"], refused=done["refused"],
        error=done["error"], reference=pinned.reference, profile=own, reported=reported, timeline=done["timeline"],
    )
    (home / "transcript.json").write_text(json.dumps(done["messages"], indent=2) + "\n", encoding="utf-8")
    write_output(str(home / "result.json"), result)
    print(f"{harness} · {model} · {case_id}: {'right' if correct else 'wrong'} · {result.latency_seconds:.1f}s · ${result.cost:.4f}" + ("" if correct else f" · {verdict}"))
    return 1 if result.error else 0


def pin_cases(config: RunConfig, todo: dict[str, list[str]]) -> None:
    """Pin each case not pinned yet, each plugin readied once for it."""
    plugins.isolate()
    for plugin, ids in todo.items():
        cases = load_output(str(CASES / f"{plugin}.json"), plugins.Cases)
        with plugins.prepared_plugin(plugin, config.sync_timeout) as root:
            manifest = plugins.load_manifest(root)
            tool = plugins.reference_tool(manifest.task(cases.task))
            for case in ids:
                arguments, refusal = cases.case(case)
                reference, rejection = asyncio.run(plugins.pin(manifest, tool, arguments, refusal, config.timeout))
                folder_of(plugin, case).mkdir(parents=True, exist_ok=True)
                write_output(str(folder_of(plugin, case) / "pinned.json"), Pinned(case=case, reference=reference, reference_error=rejection))
                print(f"pinned {case}")


def summarize(combos: list[tuple[str, str, str, str]]) -> list[dict[str, Any]]:
    rows: dict[tuple[str, str], dict[str, Any]] = {}
    for plugin, case, model, harness in combos:
        path = folder_of(plugin, case, model, harness) / "result.json"
        if not path.is_file():
            continue
        result = load_output(str(path), Result)
        row = rows.setdefault((harness, model), {"harness": harness, "model": model, "runs": 0, "correct": 0, "errors": 0, "latency_seconds": 0.0, "model_seconds": 0.0, "input_tokens": 0, "output_tokens": 0, "cost": 0.0})
        row["runs"] += 1
        row["correct"] += result.correct
        row["errors"] += result.error is not None
        for name in ("latency_seconds", "model_seconds", "input_tokens", "output_tokens", "cost"):
            row[name] += getattr(result, name)
    for row in rows.values():
        row["avg_latency_seconds"] = row.pop("latency_seconds") / row["runs"]
    return list(rows.values())


def main(config: RunConfig, overrides: list[str]) -> int:
    if config.parallel < 1:
        raise ValueError(f"parallel must be at least 1, not {config.parallel}")
    unknown = [harness.value for harness in config.harnesses if harness not in config.harness_options]
    if unknown:
        raise ValueError(f"harness_options has no {', '.join(unknown)}")
    unpriced = [model.value for model in config.models if model not in config.prices]
    if unpriced:
        raise ValueError(f"prices has no {', '.join(unpriced)}")
    models, harnesses = [model.value for model in config.models], [harness.value for harness in config.harnesses]
    if not os.environ.get(config.openrouter.api_key_env):
        raise ValueError(f"{config.openrouter.api_key_env} is not set (put it in .env)")
    tasks = config.tasks or sorted(path.name for path in plugins.TASKS.iterdir() if (CASES / f"{path.name}.json").is_file())
    missing = [plugin for plugin in tasks if not (CASES / f"{plugin}.json").is_file()]
    if missing:
        raise ValueError(f"no cases file in cases/ for {', '.join(missing)}")
    by_task = {plugin: [(plugin, case, model, harness) for case in load_output(str(CASES / f"{plugin}.json"), plugins.Cases).ids() for model in models for harness in harnesses] for plugin in tasks}
    combos = [combo for own in by_task.values() for combo in own]
    # Round-robin by task, so the runs going at once are of different plugins and no data source is asked by all its runs together.
    rounds = max(map(len, by_task.values()), default=0)
    jobs = [own[i] for i in range(rounds) for own in by_task.values() if i < len(own) and not (folder_of(*own[i]) / "result.json").is_file()]
    print(f"{len(combos)} runs, {len(combos) - len(jobs)} done before, {len(jobs)} to run, {min(config.parallel, max(len(jobs), 1))} at once")
    if jobs:
        for package in sorted({config.harness_options[harness].package for harness in config.harnesses} - {None}):
            if not npm_package_cache(OUTPUTS, package).is_dir():
                fetch_npm(package, npm_package_cache(OUTPUTS, package), config.npm_timeout)
        todo: dict[str, list[str]] = {}
        for plugin, case, _, _ in jobs:
            if not (folder_of(plugin, case) / "pinned.json").is_file() and case not in todo.setdefault(plugin, []):
                todo[plugin].append(case)
        pin_cases(config, {plugin: ids for plugin, ids in todo.items() if ids})
    deadline = config.npm_timeout + config.sync_timeout + config.timeout + SLACK

    def run(job: tuple[str, str, str, str]) -> None:
        home = folder_of(*job)
        # A run that wrote no result starts again from an empty folder.
        shutil.rmtree(home, ignore_errors=True)
        home.mkdir(parents=True)
        started = time.monotonic()
        with open(home / "run.log", "w", encoding="utf-8") as log:
            process = subprocess.Popen([sys.executable, str(ROOT / "run.py"), "one", *job, *overrides], stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
            try:
                process.wait(timeout=deadline)
            except subprocess.TimeoutExpired:
                print(f"ran past its {deadline:g}s deadline", file=log, flush=True)
            finally:
                # Descendants may outlive the run, even when it exits on its own.
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except (ProcessLookupError, PermissionError):
                    pass
                status = process.wait()
        print(f"{' · '.join(job)}: {'done' if status == 0 else f'status {status}'} in {time.monotonic() - started:.0f}s")

    with ThreadPoolExecutor(config.parallel) as pool:
        list(pool.map(run, jobs))
    rows = summarize(combos)
    OUTPUTS.mkdir(exist_ok=True)
    (OUTPUTS / "summary.json").write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    print(f"\n{'harness':<8} {'model':<34} {'runs':>5} {'correct':>8} {'errors':>7} {'avg latency':>12} {'model time':>11} {'tokens in/out':>18} {'cost':>9}")
    for row in rows:
        tokens = f"{row['input_tokens']:,}/{row['output_tokens']:,}"
        print(
            f"{row['harness']:<8} {row['model']:<34} {row['runs']:>5} {row['correct']:>8} {row['errors']:>7} {row['avg_latency_seconds']:>11.1f}s"
            f" {row['model_seconds']:>10.1f}s {tokens:>18} {'$' + format(row['cost'], '.4f'):>9}"
        )
    unfinished = [" · ".join(combo) for combo in combos if not (folder_of(*combo) / "result.json").is_file()]
    if unfinished:
        print(f"no result from {len(unfinished)} runs (see each run.log): {', '.join(unfinished)}")
        return 1
    return 0


if __name__ == "__main__":
    plugins.load_env()
    if sys.argv[1:2] == ["one"]:
        job, overrides = sys.argv[2:6], sys.argv[6:]
        sys.exit(one(load_config(RunConfig, [str(ROOT / "config.yaml"), *overrides]), *job))
    overrides = sys.argv[1:]
    sys.exit(main(load_config(RunConfig, [str(ROOT / "config.yaml"), *overrides]), overrides))
