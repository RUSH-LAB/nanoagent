"""One run: one task, one harness and one model, judged by each use case's verifier.

    ./run.sh run task=bill-split harness=pi model=deepseek/deepseek-v4-flash-0731

Each case runs in a folder of its own, outputs/task-<plugin>--task-code-hash-<8 hex>--benchmark-code-hash-<8 hex>--case-<case>--harness-<harness>--model-<model>--started-at-<start>/
(run_prefix), laid out as :class:`RunFolder`: result.json, transcript.json (the trace, our normalized view of raw/), workspace/
(what the harness wrote, its working directory) and raw/, the ground truth: every model request and its
response as they crossed the proxy (proxy.py), and the harness's own records, byte for byte (harnesses.py).
The harness gets the config's system prompt, the use case's prompt
verbatim and the task's SKILL.md, installed in the folder of its private home it reads skills from; the
use case's verifier file judges the workspace against its stored EXPECTED. A run reads only tasks/<plugin>/
(plugins.task_folder refuses any other folder), never the student's submission. A run makes only the runs `repeats` still needs of this task code
and benchmark code (plugins.task_code_hash, plugins.benchmark_code_hash), case, harness and model, so running again resumes. Every harness reaches OpenRouter
through proxy.py, which gives every model call the config's one provider, reasoning effort and output token ceiling.
It reaches no other network but the hosts its use case lists, through plugins.egress.
sweep.py runs many at once.

claude, codex and dsh run from benchmark/harnesses-npm/, which install.sh installs (npm ci) from its
package-lock.json. `run.py prepare` (install.sh) fetches every case's prepared environment's packages; a
run does not, and fails when they are missing.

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
import importlib.metadata
import json
import os
import resource
import shutil
from datetime import datetime
import sys
import tempfile
import time
import traceback
from enum import Enum
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from omegaconf import MISSING
from slimconfig import Config, Layout, Output, Workspace, load_config
from slimconfig.layouts import close_layout, open_layout

import plugins
from harnesses import RunnerResult, SubprocessRunner, coding_environment, npm_version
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


class KeptBenchmarkCode(Enum):
    """The older benchmark code hashes config.yaml may keep (kept_benchmark_code_hashes)."""

    CODE_64B2C9D3 = "64b2c9d3"


@dataclass
class HarnessOptions(Config):
    """A harness's runner options, beyond the model and its route to OpenRouter that every runner gets:
    its own sandbox mode and its tools."""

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
    # The model's context window, from OpenRouter's model list: every harness is told it, each the way it
    # takes it, so none falls back to its own guess for a model it does not know.
    context_window: int = MISSING
    prices: dict[Model, Prices] = MISSING
    # The system prompt every harness is given.
    system_prompt: str = MISSING
    # Each harness's runner options (every runner also gets the model and its route to OpenRouter).
    harness_options: dict[Harness, HarnessOptions] = MISSING
    # Older benchmark code hashes whose finished runs still count, each with why (counted).
    kept_benchmark_code_hashes: dict[KeptBenchmarkCode, str] = MISSING


@dataclass
class Result(Output):
    """A run's result, every value stated once, in five groups.

    run: which run this is: task, case, task_code_hash (plugins.task_code_hash), benchmark_code_hash
    (plugins.benchmark_code_hash), harness, harness_version, model and started_at (local time to the microsecond, YYYYMMDDTHHMMSSffffff), the parts of its folder's name.
    given: what the benchmark gives the agent: the use case's prompt (user_prompt) and the skill (name and
    text). What the harness sent the model is in the transcript.
    result: what the verifier's check(workspace) returned, verbatim (null when the run failed before check
    could run), and what failed (error); the case's EXPECTED, the answer.json the harness wrote
    (answer_json), its last reply (final_message) and the verifier file, relative to the task's folder.
    workspace: the workspace's files at the end, each in exactly one group: given (each input file the case
    shipped: unchanged, changed or removed), judged (the files EXPECTED names, that check reads) and other
    (everything else the harness left). The workspace itself is kept as the harness left it.
    efficiency: seconds (total; model, first_token and generation, on the proxy's clock, the same for every
    harness (record); tools; overhead, the rest), tokens, cost_usd, model_calls and tool_calls.
    """

    run: dict[str, Any]
    given: dict[str, Any]
    result: dict[str, Any]
    workspace: dict[str, Any]
    efficiency: dict[str, Any]


@dataclass
class Transcript(Output):
    """The run's trace: one list of entries in time order (:func:`entries`), each exactly one thing that
    happened, every entry ``{"t", "model_call", "type", "content"}``: ``t``, seconds since the harness got
    its work; ``model_call``, the number of the model call that produced it (1, 2, ... in the order the
    harness made them), null for what no model call produced. Every harness runs as a single agent.
    The types are :data:`ENTRY_TYPES`, each entry holding one content, verbatim:
      * the setup, first and at t 0 in this order: system_prompt (config.yaml's), system_prompt_modified_by_harness
        (the system prompt the harness sent, only when it differs), tool_definitions (the tools it sent),
        user_prompt (the use case's) and user_prompt_modified_by_harness (the user text holding the prompt as
        the harness sent it, only when it differs); the last three only when it made a model request;
      * written by the model: assistant_reasoning, assistant_message, assistant_tool_call (content {name,
        arguments}; also tool_call_id), each at the end of its model call;
      * executed by the harness: tool_result (the tool's output as the harness reports it; also tool_call_id,
        started_at and ended_at (its execution's; t is its ended_at), is_error and exit_code, null when the
        harness reports none) and tool_result_modified_by_harness (the result exactly as the harness sent it, when
        that does not hold the reported output, or the harness never reported the call in a failed run; also tool_call_id);
      * injected by the harness, read from its requests as sent: injected_system_message_by_harness,
        injected_user_message_by_harness and injected_developer_message_by_harness (a whole turn),
        injected_text_in_user_message_by_harness (a text part of a user message that also holds the prompt or
        tool results) and injected_text_in_tool_result_by_harness (text it sent around a tool's reported
        output; also tool_call_id);
      * the harness's events: harness_error, harness_retry, context_compaction.
    A version of the system prompt, tools or user prompt is recorded once, when a request first carries it
    (a later version at that request's time), and an injection once, when it is first sent: a turn sent again
    in a later request (its conversation so far) is not recorded again.
    ``model_calls``: every model call the proxy answered, ``{"model_call", "started_at", "ended_at"}`` in call order,
    when its request was sent and its response's last byte arrived, on the same clock as ``t``."""

    entries: list[dict[str, Any]]
    model_calls: list[dict[str, Any]]


@dataclass
class RunFolder(Layout):
    result: Result
    transcript: Transcript
    workspace: Workspace
    # The ground truth, byte for byte: the proxy's requests and responses, and the harness's own records.
    # A Workspace, as what it holds is the harnesses' formats, not the run's records.
    raw: Workspace


def run_prefix(plugin: str, task_code_hash: str, benchmark_code_hash: str, case: str, harness: str, model: str) -> str:
    """A run's folder name but its start (fresh adds --started-at-<start>): its attributes, each written as
    <attribute name>-<value>, joined by "--": task, task-code-hash, benchmark-code-hash, case, harness,
    harness-version (harness_version) and model (/ as _). No value holds "--", so the name always splits back
    into its attributes."""
    values = {
        "task": plugin, "task-code-hash": task_code_hash, "benchmark-code-hash": benchmark_code_hash, "case": case, "harness": harness,
        "harness-version": harness_version(harness), "model": model.replace("/", "_"),
    }
    for name, value in values.items():
        assert "--" not in value, f"a run's {name} {value!r} holds --, which separates a run folder's attributes"
    return "--".join(f"{name}-{value}" for name, value in values.items())


def harness_version(harness: str) -> str:
    """The release of the harness a run uses, known before it starts: the npm release benchmark/harnesses-npm
    installs (claude, codex, dsh), the hermes-agent release pyproject.toml pins, and the PI release benchmark/pi-runner
    bundles. A run's runner reports the same release (record checks it)."""
    if harness == "hermes":
        return importlib.metadata.version("hermes-agent")
    if harness == "pi":
        return json.loads((HERE / "pi-runner/node_modules/@earendil-works/pi-coding-agent/package.json").read_text(encoding="utf-8"))["version"]
    return npm_version(harness)


def counted(config: RunConfig) -> set[str]:
    """The benchmark code hashes whose finished runs count: the current one and those config.yaml keeps."""
    return {plugins.benchmark_code_hash(), *(code.value for code in config.kept_benchmark_code_hashes)}


def finished(plugin: str, task_code_hash: str, benchmark_code_hashes: set[str], case: str, harness: str, model: str) -> int:
    """How many runs of this task code, any of these benchmark codes, case, harness and model have a result.json."""
    prefixes = [run_prefix(plugin, task_code_hash, code, case, harness, model) for code in benchmark_code_hashes]
    return sum(len(list(OUTPUTS.glob(f"{prefix}--started-at-{'[0-9]' * 8}T{'[0-9]' * 12}/result.json"))) for prefix in prefixes)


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
        Proxy(route.base_url, route.provider, config.reasoning_effort, config.max_output_tokens, folder.raw / "model", route.max_uploads, plugins.CACHE / "upload-slots") as proxy,
        plugins.egress(hosts) as egress,
    ):
        done = await harnessed(config, harness, model, folder, prompt, skill, proxy.base_url, f"http://127.0.0.1:{egress}", pythons)
    # A request OpenRouter refused (or the proxy did) fails the run, whatever the harness made of it.
    done["error"] = proxy.failure or done["error"]
    done["clocks"] = list(proxy.clocks)
    # Our runners hand the harness the case's prompt verbatim, so any change to it is the harness's.
    handed = next(event["text"] for event in done["timeline"] if event["type"] == "prompt")
    if handed != prompt:
        raise RuntimeError(f"{harness}'s runner handed the harness {handed!r}, not the case's prompt verbatim")
    # The setup the harness sent and the text it injected, as its requests carried them.
    reported = {event["id"]: event["output"] for event in done["timeline"] if event["type"] == "tool"}
    done["setup"] = [{**version, "t": version["at"] - done["wall"]} for version in proxy.setup(prompt)]
    done["injected"] = [{**turn, "t": turn["at"] - done["wall"]} for turn in proxy.injected(prompt, reported, done["error"] is not None)]
    # Events reported after the fact join the others in the order they happened.
    done["timeline"].sort(key=lambda event: event["t"])
    return done


async def harnessed(config: RunConfig, harness: str, model: str, folder: RunFolder, prompt: str, skill: tuple[str, str, Path], base_url: str, egress: str, pythons: tuple[Path, ...]) -> dict[str, Any]:
    """``skill`` is the skill's name, its SKILL.md and its folder, whose other files (its resources) are installed
    beside it; ``pythons``, the installs of the case's prepared environment's Python, which the harness reads."""
    workspace, raw = folder.workspace.resolve(), folder.raw.resolve()
    key = config.openrouter.api_key_env
    given = config.harness_options[Harness(harness)].given()
    options = {"model": model, "provider": "openrouter", "base_url": base_url, "api_key_env": key, "system_prompt": config.system_prompt, "raw": str(raw / harness), "context_window": str(config.context_window), **given}
    (raw / harness).mkdir()
    command = ["node", str(HERE / "pi-runner/dist/index.js")] if harness == "pi" else [sys.executable, str(HERE / "harnesses.py"), harness]
    timeline: list[dict[str, Any]] = []
    started = wall = used = None
    result: RunnerResult | None = None
    version = None

    def stamped(event: dict[str, Any]) -> None:
        # An event a runner reports after the fact, from the harness's own record, carries when it happened (``at``).
        t = time.monotonic() - started if "at" not in event else event["at"] - wall
        timeline.append({"t": t, **event})

    try:
        with coding_environment(workspace, credentials={key}, egress=egress, reads=pythons, raw=raw) as (prefix, env):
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
            "answer": "", "output": None, "refused": None,
            "error": f"timed out after {config.timeout:g} s" if timeout else described(failure), "version": version, "wall": wall,
        }
    output, refused, failure = plugins.read_answer(workspace) if result.error is None else (None, None, None)
    return {
        "seconds": seconds, "cpu_seconds": cpu_seconds, "profile": dict(result.profile), "timeline": timeline,
        "answer": result.answer, "output": output, "refused": refused, "error": result.error or failure, "version": version, "wall": wall,
    }



def fresh(plugin: str, task_code_hash: str, benchmark_code_hash: str, case: str, model: str, harness: str) -> tuple[Path, RunFolder, str]:
    """A new run's folder, outputs/<run_prefix>--started-at-<start>/, its layout (its folders made) and its
    start."""
    started = datetime.now().strftime("%Y%m%dT%H%M%S%f")
    home = OUTPUTS / f"{run_prefix(plugin, task_code_hash, benchmark_code_hash, case, harness, model)}--started-at-{started}"
    home.mkdir(parents=True)
    return home, open_layout(str(home), RunFolder), started


def record(config: RunConfig, home: Path, folder: RunFolder, done: dict[str, Any], check: dict[str, Any] | None, case: plugins.UseCase, task_code_hash: str, benchmark_code_hash: str, started: str, skill: str, expected: Any, workspace: dict[str, Any]) -> Result:
    """The run's result (Result), written with its transcript."""
    own = dict(done["profile"])
    usage = normalize_usage(own["usage"])
    tokens = {name: usage.get(name, 0) for name in TOKENS}
    calls = sorted(({"model_call": clock["call"], "started_at": clock["started_at"] - done["wall"], "ended_at": clock["ended_at"] - done["wall"]} for clock in done["clocks"]), key=lambda call: call["model_call"])
    if done["version"] is not None and done["version"] != harness_version(config.harness.value):
        raise RuntimeError(f"{config.harness.value} reported version {done['version']}, not {harness_version(config.harness.value)}, the release the run is named for")
    trace = entries(config.system_prompt, case.prompt, done["timeline"], done["injected"], done["setup"], {call["model_call"]: call["ended_at"] for call in calls})
    # Tool time: the time any tool was running, from each tool result's start to its end, tools running at once counted once.
    spans = sorted((item["started_at"], item["ended_at"]) for item in trace if item["type"] == "tool_result" and item["started_at"] is not None)
    tools_s, reached = 0.0, float("-inf")
    for start, end in spans:
        tools_s += max(0.0, end - max(start, reached))
        reached = max(reached, end)
    # The model measures, on the proxy's clock, the same for every harness: model, each request's time from
    # its body sent to its response's last byte, summed; first_token, the first request's time to its
    # response's first event; generation, each response's time from its first event to its last byte, summed.
    clocks = done["clocks"]
    model_s = sum(clock["ended_at"] - clock["started_at"] for clock in clocks)
    first_token = next((clock["first_event_at"] - clock["started_at"] for clock in clocks if clock["first_event_at"] is not None), None)
    streamed = [clock for clock in clocks if clock["first_event_at"] is not None]
    generation = sum(clock["ended_at"] - clock["first_event_at"] for clock in streamed) if streamed else None
    result = Result(
        run={
            "task": case.plugin, "case": case.id, "task_code_hash": task_code_hash, "benchmark_code_hash": benchmark_code_hash, "harness": config.harness.value, "harness_version": harness_version(config.harness.value),
            "model": config.model.value, "started_at": started,
        },
        given={"user_prompt": case.prompt, "skill": {"name": case.skill.parent.name, "text": skill}},
        result={
            "check": check, "error": done["error"], "expected": expected, "answer_json": done["output"], "final_message": done["answer"],
            "verifier": str(case.verifier),
        },
        workspace=workspace,
        efficiency={
            "seconds": {
                "total": done["seconds"], "model": model_s, "tools": tools_s, "overhead": max(0.0, done["seconds"] - model_s - tools_s),
                "first_token": first_token, "generation": generation,
            },
            "tokens": {
                "input": tokens["prompt_tokens"], "cached_input": tokens["cached_tokens"], "cache_write": tokens["cache_write_tokens"],
                "output": tokens["completion_tokens"], "reasoning": tokens["reasoning_tokens"],
            },
            "cost_usd": cost(tokens, config.prices[config.model]),
            "model_calls": len(clocks), "tool_calls": sum(item["type"] == "assistant_tool_call" for item in trace),
        },
    )
    folder.result, folder.transcript = result, Transcript(trace, calls)
    close_layout(str(home), folder)
    return result


# The transcript's entry types, the one list of them (Transcript, the dashboard and the paper read it), each
# by its group: the setup, written by the model, executed by the harness, injected by the harness, and the
# harness's events. A run producing any other type fails.
ENTRY_TYPES = {
    "system_prompt": "setup", "system_prompt_modified_by_harness": "setup", "tool_definitions": "setup",
    "user_prompt": "setup", "user_prompt_modified_by_harness": "setup",
    "assistant_reasoning": "model", "assistant_message": "model", "assistant_tool_call": "model",
    "tool_result": "tool", "tool_result_modified_by_harness": "tool",
    "injected_system_message_by_harness": "injected", "injected_user_message_by_harness": "injected",
    "injected_developer_message_by_harness": "injected", "injected_text_in_user_message_by_harness": "injected",
    "injected_text_in_tool_result_by_harness": "injected",
    "harness_error": "event", "harness_retry": "event", "context_compaction": "event",
}
NOTE_TYPES = {"error": "harness_error", "retry": "harness_retry", "compaction": "context_compaction"}
INJECTED_TYPES = {
    "system": "injected_system_message_by_harness", "user": "injected_user_message_by_harness", "developer": "injected_developer_message_by_harness",
    "text_in_user": "injected_text_in_user_message_by_harness", "text_in_tool_result": "injected_text_in_tool_result_by_harness",
    "tool_result_modified": "tool_result_modified_by_harness",
}


def entries(system_prompt: str, prompt: str, timeline: list[dict[str, Any]], injected: list[dict[str, Any]], setup: list[dict[str, Any]], ended: dict[int, float]) -> list[dict[str, Any]]:
    """The run's trace (Transcript.entries), from the runner's timeline (sorted by t), the text the
    harness injected in its requests (proxy.injected), each version of the system prompt, tools and user
    prompt its requests carried (proxy.setup) and when each model call ended (``ended``, by call number, on
    the run's clock). An assistant_tool_call is the model's, at the end of the model call that wrote it;
    its execution is its tool_result's."""
    out: list[dict[str, Any]] = []
    current: int | None = None
    started: dict[str, float] = {}

    def entry(t: float, kind: str, content: Any, model_call: int | None = None, **metadata: Any) -> None:
        out.append({"t": t, "model_call": model_call, "type": kind, "content": content, **metadata})

    # The setup, first and in this order (the sort is stable): the benchmark's system prompt, the version the
    # harness first sent when it differs, the tools, the use case's prompt and the harness's first version of
    # it when it differs. A later version, when a request first carries it.
    versions = {"system": "system_prompt_modified_by_harness", "tools": "tool_definitions", "user": "user_prompt_modified_by_harness"}
    first = {version["part"]: version["content"] for version in setup if version["first"]}
    entry(0.0, "system_prompt", system_prompt)
    if "system" in first and first["system"] != system_prompt:
        entry(0.0, versions["system"], first["system"])
    if "tools" in first:
        entry(0.0, versions["tools"], first["tools"])
    entry(0.0, "user_prompt", prompt)
    if "user" in first and first["user"] != prompt:
        entry(0.0, versions["user"], first["user"])
    for version in setup:
        if not version["first"]:
            entry(version["t"], versions[version["part"]], version["content"])
    for event in timeline:
        t, kind = event["t"], event["type"]
        if kind == "subagent_start" or "parent" in event:
            # Every harness runs as a single agent loop, its subagent tools off (README.md).
            raise RuntimeError(f"the harness started a subagent ({json.dumps(event)}), but every harness runs as a single agent")
        if kind == "call":
            current = (current or 0) + 1
        elif kind == "delta":
            wanted = "assistant_reasoning" if event["kind"] == "reasoning" else "assistant_message"
            if out[-1]["type"] == wanted and out[-1]["model_call"] == current:
                out[-1]["content"] += event["text"]
            else:
                entry(t, wanted, event["text"], current)
        elif kind == "tool_start":
            started[event["id"]] = t
        elif kind == "tool":
            if current not in ended:
                raise RuntimeError(f"tool call {event['id']} came from model call {current}, which the proxy has no clock for")
            entry(ended[current], "assistant_tool_call", {"name": event["name"], "arguments": event["arguments"]}, current, tool_call_id=event["id"])
            entry(t, "tool_result", event["output"], None, tool_call_id=event["id"], started_at=started.get(event["id"]), ended_at=t, is_error=event["is_error"], exit_code=event.get("exit_code"))
        elif kind == "note":
            if event["kind"] == "injected":
                continue
            entry(t, NOTE_TYPES[event["kind"]], event["text"])
    for turn in injected:
        entry(turn["t"], INJECTED_TYPES[turn["source"]], turn["text"], **({"tool_call_id": turn["tool_call_id"]} if "tool_call_id" in turn else {}))
    out.sort(key=lambda item: item["t"])
    if unknown := sorted({item["type"] for item in out} - set(ENTRY_TYPES)):
        raise RuntimeError(f"the trace has entry types outside run.ENTRY_TYPES: {unknown}")
    return out


def outcome(result: dict[str, Any]) -> str:
    """right, wrong or error, from a Result's result group: error when the run failed before check could run."""
    return "error" if result["check"] is None else "right" if result["check"]["correct"] else "wrong"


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


def run_use_case(config: RunConfig, task_code_hash: str, benchmark_code_hash: str, case: plugins.UseCase) -> Result:
    """A use case, worked once: the skill installed, the case's prompt sent verbatim, and the case's
    standalone verifier file judging the workspace against its EXPECTED."""
    verifier = plugins.load_verifier(plugins.TASKS / case.plugin / case.verifier)
    home, folder, started = fresh(case.plugin, task_code_hash, benchmark_code_hash, case.id, config.model.value, config.harness.value)
    try:
        return work_use_case(config, task_code_hash, benchmark_code_hash, case, verifier, home, folder, started)
    except Exception:
        # Setup that fails leaves the run no result: its error is kept in the run's folder.
        (home / "setup_error.txt").write_text(traceback.format_exc(), encoding="utf-8")
        raise


def work_use_case(config: RunConfig, task_code_hash: str, benchmark_code_hash: str, case: plugins.UseCase, verifier: Any, home: Path, folder: RunFolder, started: str) -> Result:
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
    return record(config, home, folder, done, check, case, task_code_hash, benchmark_code_hash, started, skill, verifier.EXPECTED, workspace_record(case, verifier.EXPECTED, workspace))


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
    plugins.isolate()
    use_cases = {case.id: case for case in plugins.use_cases(config.task)}
    if not use_cases:
        raise ValueError(f"{config.task} has no use cases in tasks/{config.task}/use-cases/")
    for case in use_cases.values():
        plugins.load_verifier(plugins.TASKS / case.plugin / case.verifier)
        # A harness skips a skill whose frontmatter it cannot parse, and harnesses parse differently.
        plugins.skill_frontmatter(case.skill.read_text(encoding="utf-8"))
    ids = list(use_cases)
    task_code_hash, benchmark_code_hash = plugins.task_code_hash(config.task), plugins.benchmark_code_hash()
    todo = []
    for case_id in ids:
        done = finished(config.task, task_code_hash, counted(config), case_id, config.harness.value, config.model.value)
        todo += [case_id] * max(0, config.repeats - done)
        if done:
            print(f"{config.task} · {config.harness.value} · {config.model.value} · {case_id}: {done} finished run(s) of task code {task_code_hash} and benchmark code {sorted(counted(config))}, {config.repeats} wanted")
    if not todo:
        return 0
    errors = 0

    def report(result: Result) -> None:
        nonlocal errors
        errors += result.result["error"] is not None
        print(
            f"{config.task} · {config.harness.value} · {config.model.value} · {result.run['case']}: {outcome(result.result)} · {result.efficiency['seconds']['total']:.1f}s · ${result.efficiency['cost_usd']:.4f}"
            + ("" if outcome(result.result) == "right" else f" · {result.result['error'] if result.result['check'] is None else result.result['check']['reason']}"),
            flush=True,
        )

    for case_id in todo:
        report(run_use_case(config, task_code_hash, benchmark_code_hash, use_cases[case_id]))
    return 1 if errors else 0


def prepare() -> int:
    """install.sh: fetch every case's prepared environment's packages into plugins.ENV_CACHE, from a copy of
    its project, so a run builds it offline."""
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
        sys.exit(prepare())
    sys.exit(main(load_config(RunConfig, [str(HERE / "config.yaml"), *sys.argv[1:]])))
