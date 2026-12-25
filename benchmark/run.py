"""One run: one use case of one task, on one harness and one model, judged by the case's verifier.

    ./run.sh run task=bill-split "case='001'" harness=pi model=deepseek/deepseek-v4.1-flash-1017

The run has a folder of its own, outputs/task-<plugin>--task-code-hash-<8 hex>--benchmark-version-<version>--case-<case>--harness-<harness>--model-<model>--started-at-<start>/
(run_prefix), laid out as :class:`RunFolder`: result.json, transcript.json (the trace, our normalized view of raw/), workspace/
(what the harness wrote, its working directory) and raw/, the ground truth: every model request and its
response as they crossed the proxy (proxy.py), and the harness's own records, byte for byte (harnesses.py).
The harness gets the config's system prompt, the use case's prompt
verbatim (a relative case's, and its files, rendered for the run's date: rundate.py) and the task's skill folder, installed in the folder of its private home it reads skills from; the
use case's verifier file, run by the task's Python environment the agent got (plugins.judge), judges what the run left
(its folder: workspace/, transcript.json and raw/) against its EXPECTED, once transcript.json is written and before
result.json is. A run reads only tasks/<category>/<plugin>/
(plugins.task_folder refuses any other folder), never the student's submission. A run is made only when its case has fewer than `repeats` finished runs of this task code
and benchmark version (plugins.task_code_hash, plugins.benchmark_version), harness and model, so running again resumes. Every harness reaches OpenRouter
through proxy.py, which gives every model call its model's provider and output token ceiling and the config's reasoning effort.
It reaches no other network but the hosts its use case lists, through plugins.egress.
Every run is independent of the others, its own process with its own folders and ports: sweep.py
schedules each (task, case, harness, model, repeat) as its own run, many at once.

claude, codex and dsh run from benchmark/harnesses-npm/, which install.sh installs (npm ci) from its
package-lock.json. Before a run starts, its task's Python environment's packages are fetched online into
plugins.ENV_CACHE (plugins.env_fetch: by main, and by sweep.py for each of its tasks before any run), and
the run builds the environment offline from there.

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
    every token generated (reasoning broken out). Both as the provider reports them with each model call,
    in the responses the proxy kept (proxy.spent).
  * cost: the cost the provider reports with each model call, summed, from the same responses, alike for
    every harness; the harness's own figures (its cost, its own clock) are kept as `reported`.
  * cpu seconds: the CPU time the run's processes used while the harness worked.
"""

import asyncio
import hashlib
import importlib.metadata
import json
import os
import platform
import re
import resource
import shutil
from datetime import date, datetime
import sys
import tempfile
import time
import traceback
from enum import Enum
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from omegaconf import MISSING
from slimconfig import Config, Layout, Output, Workspace, load_config, write_output
from slimconfig.layouts import close_layout, open_layout

import apps
import plugins
from harnesses import RunnerResult, SubprocessRunner, coding_environment, npm_version
from profiler import accumulate_usage
from proxy import Proxy, spent

HERE = Path(__file__).resolve().parent
OUTPUTS = plugins.ROOT / "outputs"
# The seconds every harness waits for one call of an MCP server's tool. Their own limits differ, from 30 s to hours.
TOOL_TIMEOUT = 600
# The harnesses made from a provided one, each harnesses/<name>/harness.yaml (variant).
HARNESSES = plugins.ROOT / "harnesses"
# Every run's sandbox folder is ~/.cache/agents/<8 random characters>/, which holds the agent's workspace while it works: no
# name in it says that this is a benchmark, or which run. A short path whatever the checkout's, so
# the Unix sockets a harness binds in its temp folder fit macOS's 104 bytes (103 and the closing NUL). The longest
# is Hermes's execute_code's, tmp/hermes_rpc_<32 hex>.sock (harnesses.hermes_socket_in_temp).
SANDBOXES = Path.home() / ".cache" / "agents"
LONGEST_SOCKET = Path("x" * 8, "tmp", f"hermes_rpc_{'0' * 32}.sock")
# A Python runner: harnesses.py, run without its folder on sys.path (-P), so it never lists benchmark/, which
# the sandbox refuses; its one sibling module, profiler.py, is loaded from its file.
RUNNER = (
    "import importlib.util, runpy, sys; spec = importlib.util.spec_from_file_location('profiler', sys.argv[1]); "
    "spec.loader.exec_module(sys.modules.setdefault('profiler', importlib.util.module_from_spec(spec))); "
    "sys.argv = sys.argv[2:]; runpy.run_path(sys.argv[0], run_name='__main__')"
)
TOKENS = ("prompt_tokens", "completion_tokens", "cached_tokens", "cache_write_tokens", "reasoning_tokens")


class Harness(Enum):
    """The harnesses with a runner of their own in harnesses.py (pi's in pi-runner/): the provided five and any
    added (README.md, "Adding or improving a harness"). A run's harness is one of them or a variant of one (:func:`variant`)."""

    CLAUDE = "claude"
    CODEX = "codex"
    HERMES = "hermes"
    HERMES_LEAN = "hermes-lean"
    PI = "pi"
    DSH = "dsh"
    # pi with one python tool in place of its coding tools, its interpreter kept for the whole run (pi-runner/src/repl.ts).
    PI_REPL = "pi-repl"


def variant(harness: str) -> dict[str, Any] | None:
    """A provided harness improved (README.md, "Adding or improving a harness"): harnesses/<harness>/harness.yaml,
    holding its ``base`` (a provided harness, whose runner and options it runs with) and maybe a ``system_prompt``
    added to config.yaml's and ``mcp_servers``, the tools it adds: each server ``{"command", "args"}``, which the
    harness starts in the run's sandbox, a ``./`` path naming a file of harnesses/<harness>/. None for a provided
    harness; a clear failure for any other name or a malformed file."""
    provided = [member.value for member in Harness]
    if harness in provided:
        return None
    file = HARNESSES / harness / "harness.yaml"
    if "--" in harness or not file.is_file():
        raise ValueError(f"there is no harness {harness}: it is neither one of {', '.join(provided)} nor harnesses/{harness}/harness.yaml")
    spec = yaml.safe_load(file.read_text(encoding="utf-8"))
    if not isinstance(spec, dict) or "base" not in spec or not set(spec) <= {"base", "system_prompt", "mcp_servers"}:
        raise ValueError(f"{file} must hold base and maybe system_prompt and mcp_servers, not {spec!r}")
    if spec["base"] not in provided:
        raise ValueError(f"{file}'s base must be one of {', '.join(provided)}, not {spec['base']!r}")
    if "system_prompt" in spec and (not isinstance(spec["system_prompt"], str) or not spec["system_prompt"].strip()):
        raise ValueError(f"{file}'s system_prompt must be text")
    servers = spec.get("mcp_servers", {})
    if not isinstance(servers, dict) or "mcp_servers" in spec and not servers:
        raise ValueError(f"{file}'s mcp_servers must map server names to servers")
    for name, server in servers.items():
        # The names every harness takes (dsh's mcp-client allows the fewest: [A-Za-z0-9_-]{1,32}).
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", name):
            raise ValueError(f"{file}'s MCP server name {name!r} must be 1 to 32 letters, digits, _ or -")
        if not isinstance(server, dict) or set(server) != {"command", "args"} or not isinstance(server["command"], str) or not isinstance(server["args"], list) or not all(isinstance(arg, str) for arg in server["args"]):
            raise ValueError(f"{file}'s MCP server {name} must be {{command: <text>, args: [<text>, ...]}}, not {server!r}")
    return spec


def mcp_servers(harness: str) -> dict[str, dict[str, Any]]:
    """A variant's MCP servers as its harness starts them: each ``./`` path made the absolute path of its file in
    harnesses/<harness>/, which must exist."""
    folder = (HARNESSES / harness).resolve()

    def resolved(value: str) -> str:
        if not value.startswith("./"):
            return value
        if not (folder / value).is_file():
            raise FileNotFoundError(f"harnesses/{harness}/harness.yaml names {value}, which harnesses/{harness}/ does not hold")
        return str(folder / value)

    servers = (variant(harness) or {}).get("mcp_servers", {})
    return {name: {"command": resolved(server["command"]), "args": [resolved(arg) for arg in server["args"]]} for name, server in servers.items()}


def base(harness: str) -> str:
    """The provided harness a run's harness runs on: itself, or a variant's base."""
    spec = variant(harness)
    return harness if spec is None else spec["base"]


class Model(Enum):
    """The models a run may use, by OpenRouter id: each needs its settings in the config's models (README.md)."""

    DEEPSEEK_V4_1_FLASH = "deepseek/deepseek-v4.1-flash-1017"
    GPT_6_LUNA = "openai/gpt-6-luna"
    GEMINI_3_1_FLASH_LITE = "google/gemini-3.1-flash-lite"
    GEMINI_3_5_FLASH_LITE = "google/gemini-3.5-flash-lite"
    QWEN3_CODER_NEXT = "qwen/qwen3-coder-next"
    QWEN3_7_FLASH = "qwen/qwen3.7-flash"
    GPT_OSS_120B = "openai/gpt-oss-120b"
    GPT_5_NANO = "openai/gpt-5-nano"
    QWEN_3_5_FLASH = "qwen/qwen3.5-flash-02-23"
    GLM_5_3_FLASH = "z-ai/glm-5.3-flash"


@dataclass
class HarnessOptions(Config):
    """A harness's runner options, beyond the model and its route to OpenRouter that every runner gets:
    its own sandbox mode and its tools."""

    sandbox: str | None = None
    tools: str | None = None
    # pi-repl: "stateful", the python tool in place of PI's coding tools (pi-runner/src/repl.ts).
    python: str | None = None
    # The folder of the harness's home it reads skills from, where the run installs the case's skill.
    skills: str = MISSING

    def given(self) -> dict[str, str]:
        return {name: value for name, value in vars(self).items() if value is not None}


@dataclass
class OpenRouter(Config):
    """Where every harness reaches its model: OpenRouter's API root and the variable holding its key (so the
    key is never in a config)."""

    base_url: str = MISSING
    api_key_env: str = MISSING
    # The most request bodies uploading to OpenRouter at once, across every run on this machine (proxy.py).
    max_uploads: int = MISSING


@dataclass
class Prices(Config):
    """USD per million tokens the provider lists: input sent uncached, read from its cache, written to it, and
    output. The paper's setup table states them; a run's cost is the one the provider reports (proxy.spent)."""

    input: float = MISSING
    cached_input: float = MISSING
    cache_write: float = MISSING
    output: float = MISSING


@dataclass
class ModelSettings(Config):
    """A model's settings, from OpenRouter: the one provider serving every call (proxy.py pins it, with no
    fallback), the model's output limit and context window there, what it takes as input, and its prices."""

    provider: str = MISSING
    # The most output tokens every model call may take, whatever the harness (proxy.py sets it).
    max_output_tokens: int = MISSING
    # The model's context window: every harness is told it, each the way it takes it, so none falls back to its
    # own guess for a model it does not know.
    context_window: int = MISSING
    # What the model takes as input (text, image): every harness with a setting for it is told it, so none offers
    # the model an input it cannot read, nor withholds one it can.
    input_modalities: list[str] = MISSING
    prices: Prices = field(default_factory=Prices)


@dataclass
class RunConfig(Config):
    # The run's plugin in tasks/, its use case (the id of a use-cases/<id>.json), harness and model: each given on
    # the command line, and required.
    task: str | None = MISSING
    case: str | None = MISSING
    # A provided harness (Harness) or a variant of one (harnesses/<name>/harness.yaml).
    harness: str | None = MISSING
    model: Model | None = MISSING
    # Finished runs the case needs of this code, harness and model: the run is made only when it has fewer.
    repeats: int = MISSING
    # Seconds the harness may take before the run fails.
    timeout: float = MISSING
    openrouter: OpenRouter = field(default_factory=OpenRouter)
    # The reasoning effort every model call requests, whatever the harness (proxy.py sets it).
    reasoning_effort: str = MISSING
    # Each model's own settings.
    models: dict[Model, ModelSettings] = MISSING
    # The system prompt every harness is given.
    system_prompt: str = MISSING
    # Each harness's runner options (every runner also gets the model and its route to OpenRouter).
    harness_options: dict[Harness, HarnessOptions] = MISSING


@dataclass
class Result(Output):
    """A run's result, every value stated once, in five groups.

    run: which run this is: task, case, task_code_hash (plugins.task_code_hash), benchmark_version
    (plugins.benchmark_version), harness, harness_version, model and started_at (local time to the microsecond, YYYYMMDDTHHMMSSffffff), the parts of its folder's name;
    and date, the date in the case's time_zone when it started (YYYY-MM-DD): the date its harness and sandbox give the agent,
    and the one a relative case is rendered for (rundate.py); and platform, the system it ran on (platform.platform(): on WSL2 its
    kernel names it).
    given: what the benchmark gives the agent: the use case's prompt (user_prompt, a relative case's rendered), the skill (name and
    text) and the harness (a variant's harness.yaml as written; null for a provided harness), and, for a case with apps, each app's data file (apps), relative to the task's folder. What the harness sent the model is in the transcript.
    result: what the verifier's check(run) returned on the run's folder, verbatim (null when the harness
    failed, so check did not run), and what failed (error); the case's EXPECTED, the harness's last reply
    (final_message) and the verifier file, relative to the task's folder.
    workspace: the workspace's files at the end, each in exactly one group: given (each input file the case
    shipped: unchanged, changed or removed) and other (everything else the harness left). The workspace
    itself is kept as the harness left it.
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


@dataclass
class AppRunFolder(RunFolder):
    """A run's folder when its case comes with apps."""

    # Each app's <app>/calls.jsonl, every call the agent made, and <app>/state.json, its data as they left it (apps.Connectors).
    apps: Workspace


def run_prefix(plugin: str, task_code_hash: str, benchmark_version: str, case: str, harness: str, model: str) -> str:
    """A run's folder name but its start (fresh adds --started-at-<start>): its attributes, each written as
    <attribute name>-<value>, joined by "--": task, task-code-hash, benchmark-version, case, harness,
    harness-version (harness_version) and model (/ as _). No value holds "--", so the name always splits back
    into its attributes."""
    values = {
        "task": plugin, "task-code-hash": task_code_hash, "benchmark-version": benchmark_version, "case": case, "harness": harness,
        "harness-version": harness_version(harness), "model": model.replace("/", "_"),
    }
    for name, value in values.items():
        assert "--" not in value, f"a run's {name} {value!r} holds --, which separates a run folder's attributes"
    return "--".join(f"{name}-{value}" for name, value in values.items())


# hermes-lean's release suffix, harnesses.HERMES_LEAN, which its runner reports (record checks the two agree).
HERMES_LEAN = "lean.2"


def harness_version(harness: str) -> str:
    """The release of the harness a run uses, known before it starts: the npm release benchmark/harnesses-npm
    installs (claude, codex, dsh), the hermes-agent release pyproject.toml pins, and the PI release benchmark/pi-runner
    bundles. A run's runner reports the same release (record checks it). A variant's is its base's and the code hash
    of harnesses/<harness>/ (plugins.code_hash), <release>+<8 hex>, so a changed variant starts its runs afresh."""
    if variant(harness) is not None:
        return f"{harness_version(base(harness))}+{plugins.code_hash(HARNESSES / harness)}"
    if harness == "hermes":
        return importlib.metadata.version("hermes-agent")
    if harness == "hermes-lean":
        return f"{importlib.metadata.version('hermes-agent')}+{HERMES_LEAN}"
    if harness == "pi":
        return json.loads((HERE / "pi-runner/node_modules/@earendil-works/pi-coding-agent/package.json").read_text(encoding="utf-8"))["version"]
    if harness == "pi-repl":
        return f"{harness_version('pi')}+repl.{hashlib.sha256((HERE / 'pi-runner/src/repl.ts').read_bytes()).hexdigest()[:8]}"
    return npm_version(harness)


def finished(plugin: str, task_code_hash: str, benchmark_version: str, case: str, harness: str, model: str) -> int:
    """How many runs of this task code, benchmark version, case, harness and model have a result.json."""
    return len(list(OUTPUTS.glob(f"{run_prefix(plugin, task_code_hash, benchmark_version, case, harness, model)}--started-at-{'[0-9]' * 8}T{'[0-9]' * 12}/result.json")))


def system_prompt(config: RunConfig) -> str:
    """The system prompt the run's harness gets: config.yaml's, and a variant's addition after it."""
    spec = variant(config.harness) or {}
    return config.system_prompt + (f"\n\n{spec['system_prompt']}" if "system_prompt" in spec else "")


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


async def work(config: RunConfig, harness: str, model: str, folder: RunFolder, workspace: Path, time_zone: str, prompt: str, skill: tuple[str, str, Path], hosts: tuple[str, ...], venv: Path, pythons: tuple[Path, ...], office: Path | None, connectors: apps.Connectors) -> dict[str, Any]:
    """The harness given the prompt in its sandbox, in ``workspace`` and on ``time_zone``'s clock, its model calls through the proxy and the internet
    only at the case's ``hosts`` (plugins.egress), with the case's apps (``connectors``), timed: what it did, before it is put in the standard's terms."""
    route, settings = config.openrouter, config.models[Model(model)]
    with (
        Proxy(route.base_url, os.environ[route.api_key_env], model, settings.provider, config.reasoning_effort, settings.max_output_tokens, folder.raw / "model", route.max_uploads, plugins.CACHE / "upload-slots") as proxy,
        plugins.egress(hosts) as egress,
    ):
        done = await harnessed(config, harness, model, folder.raw.resolve(), workspace, time_zone, prompt, skill, proxy.base_url, proxy.token, f"http://127.0.0.1:{egress}", venv, pythons, office, connectors)
    # A request OpenRouter refused (or the proxy did), or a bug in an app, fails the run, whatever the harness made of it.
    done["error"] = proxy.failure or connectors.failure or done["error"]
    done["clocks"] = list(proxy.clocks)
    # Our runners hand the harness the case's prompt verbatim, so any change to it is the harness's.
    handed = next((event["text"] for event in done["timeline"] if event["type"] == "prompt"), None)
    if handed is None:
        raise RuntimeError(f"{harness}'s runner ended before it handed the harness the prompt: {done['error']}")
    if handed != prompt:
        raise RuntimeError(f"{harness}'s runner handed the harness {handed!r}, not the case's prompt verbatim")
    # The setup the harness sent and the text it injected, as its requests carried them.
    reported = {event["id"]: event["output"] for event in done["timeline"] if event["type"] == "tool"}
    done["setup"] = [{**version, "t": version["at"] - done["wall"]} for version in proxy.setup(prompt)]
    done["injected"] = [{**turn, "t": turn["at"] - done["wall"]} for turn in proxy.injected(prompt, reported, done["error"] is not None)]
    # Events reported after the fact join the others in the order they happened.
    done["timeline"].sort(key=lambda event: event["t"])
    return done


async def harnessed(config: RunConfig, harness: str, model: str, raw: Path, workspace: Path, time_zone: str, prompt: str, skill: tuple[str, str, Path], base_url: str, token: str, egress: str, venv: Path, pythons: tuple[Path, ...], office: Path | None, connectors: apps.Connectors) -> dict[str, Any]:
    """``skill`` is the skill's name, its SKILL.md and its folder, installed whole (subfolders and
    file modes kept); ``venv``, the task's Python environment, active and first on PATH, and ``pythons``, the Python install it runs on, which the harness reads;
    ``office``, the machine's LibreOffice, for a task that needs it."""
    key = config.openrouter.api_key_env
    # A variant runs on its base's runner and options, with its system prompt and MCP servers.
    runner_name = base(harness)
    given = config.harness_options[Harness(runner_name)].given()
    options = {"model": model, "provider": "openrouter", "base_url": base_url, "api_key_env": key, "system_prompt": system_prompt(config), "raw": str(raw / runner_name), "context_window": str(config.models[Model(model)].context_window), "input_modalities": ",".join(config.models[Model(model)].input_modalities), **given}
    (raw / runner_name).mkdir()
    command = ["node", str(HERE / "pi-runner/dist/index.js")] if runner_name in ("pi", "pi-repl") else [sys.executable, "-P", "-c", RUNNER, str(HERE / "profiler.py"), str(HERE / "harnesses.py"), runner_name]
    timeline: list[dict[str, Any]] = []
    started = wall = used = None
    result: RunnerResult | None = None
    version = None

    def stamped(event: dict[str, Any]) -> None:
        # An event a runner reports after the fact, from the harness's own record, carries when it happened (``at``).
        t = time.monotonic() - started if "at" not in event else event["at"] - wall
        timeline.append({"t": t, **event})

    try:
        # The run's sandbox folder, which holds the venv (work_use_case), gets the harness's home, temp and bin.
        # A variant's folder is read too: its MCP servers' files, which the harness starts in the sandbox.
        reads = (*pythons, *([HARNESSES / harness] if runner_name != harness else []))
        prefix, env = coding_environment(workspace, venv.parent, time_zone=time_zone, credentials={key: token}, proxy=base_url, egress=egress, venv=venv, reads=reads, raw=raw, office=office)
        name, _, source = skill
        shutil.copytree(source, Path(env["HOME"]) / given["skills"] / name, copy_function=shutil.copy2)
        own = mcp_servers(harness)
        if both := set(own) & set(connectors.apps):
            raise ValueError(f"{harness}'s MCP servers and the case's apps share the names {sorted(both)}")
        # The case's apps are MCP servers beside the variant's: each a relay in the sandbox to the app, outside it.
        with connectors.served(Path(env["TMPDIR"])) as served:
            if servers := own | served:
                options |= {"mcp_servers": json.dumps(servers), "tool_timeout": str(TOOL_TIMEOUT)}
            runner = SubprocessRunner(runner_name, command, cwd=workspace, options=options, prefix=prefix, env=env, )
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
            "answer": "",
            "error": f"timed out after {config.timeout:g} s" if timeout else described(failure), "version": version, "wall": wall,
        }
    return {
        "seconds": seconds, "cpu_seconds": cpu_seconds, "profile": dict(result.profile), "timeline": timeline,
        "answer": result.answer, "error": result.error, "version": version, "wall": wall,
    }



def fresh(plugin: str, task_code_hash: str, benchmark_version: str, case: str, model: str, harness: str, layout: type[RunFolder]) -> tuple[Path, RunFolder, str]:
    """A new run's folder, outputs/<run_prefix>--started-at-<start>/, its ``layout`` (its folders made) and its
    start."""
    started = datetime.now().strftime("%Y%m%dT%H%M%S%f")
    home = OUTPUTS / f"{run_prefix(plugin, task_code_hash, benchmark_version, case, harness, model)}--started-at-{started}"
    home.mkdir(parents=True)
    return home, open_layout(str(home), layout), started


def record(config: RunConfig, home: Path, folder: RunFolder, done: dict[str, Any], venv: Path, case: plugins.UseCase, today: date, prompt: str, task_code_hash: str, benchmark_version: str, started: str, skill: str, workspace: dict[str, Any]) -> Result:
    """The run's result (Result): its transcript written first, then the verifier, run in ``venv``, the task's
    Python environment the agent got: its EXPECTED and, when the harness ended without an error, its check(run)
    on the run's folder; then result.json. ``today`` is the run's date and ``prompt`` the prompt the agent got."""
    usage, cost_usd = spent(folder.raw / "model")
    tokens = {name: usage.get(name, 0) for name in TOKENS}
    calls = sorted(({"model_call": clock["call"], "started_at": clock["started_at"] - done["wall"], "ended_at": clock["ended_at"] - done["wall"]} for clock in done["clocks"]), key=lambda call: call["model_call"])
    if done["version"] is not None and done["version"] != harness_version(base(config.harness)):
        raise RuntimeError(f"{config.harness} reported version {done['version']}, not {harness_version(base(config.harness))}, the release the run is named for")
    trace = entries(system_prompt(config), prompt, done["timeline"], done["injected"], done["setup"], {call["model_call"]: call["ended_at"] for call in calls})
    write_output(str(home / "transcript.json"), Transcript(trace, calls))
    judged = plugins.judge(plugins.task_folder(case.plugin) / case.verifier, venv, today if case.relative else None, None if done["error"] is not None else home)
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
            "task": case.plugin, "case": case.id, "task_code_hash": task_code_hash, "benchmark_version": benchmark_version, "harness": config.harness, "harness_version": harness_version(config.harness),
            "model": config.model.value, "started_at": started, "date": today.isoformat(), "time_zone": case.time_zone, "platform": platform.platform(),
        },
        given={"user_prompt": prompt, "skill": {"name": case.skill.parent.name, "text": skill}, "harness": variant(config.harness), **({"apps": {app: str(path) for app, path in case.apps}} if case.apps else {})},
        result={
            "check": judged["check"], "error": done["error"], "expected": judged["expected"], "final_message": done["answer"],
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
            "cost_usd": cost_usd,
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


def workspace_record(files: dict[str, bytes], workspace: Path) -> dict[str, Any]:
    """The workspace's files at the end, each in one group: given (``files``, as the agent got them) or other (Result.workspace)."""
    given = {}
    for name, data in files.items():
        path = workspace / name
        given[name] = "removed" if not path.is_file() else "unchanged" if path.read_bytes() == data else "changed"
    left = sorted(str(path.relative_to(workspace)) for path in workspace.rglob("*") if path.is_file())
    other = [name for name in left if name not in given]
    return {"given": given, "other": other}


def run_use_case(config: RunConfig, task_code_hash: str, benchmark_version: str, case: plugins.UseCase) -> Result:
    """A use case, worked once: the skill installed, the case's prompt sent verbatim, and the case's
    standalone verifier file judging the run's folder against its EXPECTED."""
    home, folder, started = fresh(case.plugin, task_code_hash, benchmark_version, case.id, config.model.value, config.harness, AppRunFolder if case.apps else RunFolder)
    try:
        return work_use_case(config, task_code_hash, benchmark_version, case, home, folder, started)
    except Exception:
        # Setup that fails leaves the run no result: its error is kept in the run's folder.
        (home / "setup_error.txt").write_text(traceback.format_exc(), encoding="utf-8")
        raise


def work_use_case(config: RunConfig, task_code_hash: str, benchmark_version: str, case: plugins.UseCase, home: Path, folder: RunFolder, started: str) -> Result:
    # The run's date, fixed once: the date in the case's time zone, which the harness and its sandbox give the agent, and
    # the one a relative case's prompt, files and verifier are rendered for.
    today = case.today()
    prompt, files = case.inputs(today)
    # The run's sandbox folder (SANDBOXES), short so a Unix socket's path in its temp folder fits macOS's 104 bytes
    # (a run folder's path is longer): the agent's workspace, the task's Python environment, built offline
    # before the harness starts, off its clock (the harness reads it and the Python install it runs on), and
    # the harness's home, temp and bin (coding_environment). The verifier runs in that environment too, which the
    # harness cannot write: once before the harness starts, so a verifier that cannot compute its EXPECTED fails
    # the setup, and once its run is recorded. Removed then: raw/ keeps the harness's records.
    skill = case.skill.read_text(encoding="utf-8")
    SANDBOXES.mkdir(parents=True, exist_ok=True)
    sandbox = Path(tempfile.mkdtemp(prefix="", dir=SANDBOXES)).resolve()
    try:
        workspace = sandbox / "workspace"
        workspace.mkdir()
        # The case's inputs: the files its workspace starts with, each with its stored modification time if any.
        times_file = plugins.task_folder(case.plugin) / "use-cases" / "files" / f"{case.id}.mtimes.json"
        times = json.loads(times_file.read_text(encoding="utf-8")) if times_file.is_file() else {}
        for name, data in files.items():
            (workspace / name).parent.mkdir(parents=True, exist_ok=True)
            (workspace / name).write_bytes(data)
            if name in times:
                os.utime(workspace / name, (times[name], times[name]))
        venv = sandbox / "venv"
        plugins.env_sync(case.env, venv, offline=True)
        plugins.judge(plugins.task_folder(case.plugin) / case.verifier, venv, today if case.relative else None)
        lines = (venv / "pyvenv.cfg").read_text(encoding="utf-8").splitlines()
        pythons = (Path(next(line.partition("=")[2].strip() for line in lines if line.partition("=")[0].strip() == "home")).parent,)
        office = plugins.libreoffice() if plugins.needs_libreoffice(case.env) else None
        connectors = apps.Connectors(apps.load(case.app_data(today), today), home / "apps", workspace)
        try:
            done = asyncio.run(work(config, config.harness, config.model.value, folder, workspace, case.time_zone, prompt, (case.skill.parent.name, skill, case.skill.parent), case.hosts, venv, pythons, office, connectors))
        finally:
            # The workspace as the harness left it joins the run's folder, where the verifier reads it.
            folder.workspace.rmdir()
            shutil.move(workspace, folder.workspace)
        # A relative case's dates hold only for the day it was rendered for: a run that crossed midnight gave the
        # agent two dates, and has no result.
        if case.relative and (ended := case.today()) != today:
            raise RuntimeError(f"the run crossed midnight: its case was rendered for {today}, but the date in {case.time_zone} was {ended} when its harness ended")
        return record(config, home, folder, done, venv, case, today, prompt, task_code_hash, benchmark_version, started, skill, workspace_record(files, folder.workspace))
    finally:
        shutil.rmtree(sandbox)


def main(config: RunConfig) -> int:
    for name in ("task", "case", "harness", "model"):
        if getattr(config, name) is None:
            raise ValueError(f"{name}= is required: one run is one use case of one task, on one harness and one model")
    if Harness(base(config.harness)) not in config.harness_options:
        raise ValueError(f"harness_options has no {base(config.harness)}")
    if config.model not in config.models:
        raise ValueError(f"models has no {config.model.value}: add its settings to benchmark/config.yaml (README.md)")
    modalities = config.models[config.model].input_modalities
    if "text" not in modalities or not set(modalities) <= {"text", "image"}:
        raise ValueError(f"{config.model.value}'s input_modalities must hold text and maybe image, not {modalities}")
    if not os.environ.get(config.openrouter.api_key_env):
        raise ValueError(f"{config.openrouter.api_key_env} is not set: run through run.sh, which loads .env")
    socket = os.fsencode(SANDBOXES.resolve() / LONGEST_SOCKET)
    if len(socket) > 103:
        raise ValueError(f"a run's longest Unix socket, {os.fsdecode(socket)}, is {len(socket)} bytes, over the 103 macOS allows (Linux: 107): the home folder's path is too long")
    use_cases = {case.id: case for case in plugins.use_cases(config.task)}
    if config.case not in use_cases:
        raise ValueError(f"{config.task} has no use case {config.case}: tasks/{config.task}/use-cases/ holds {', '.join(use_cases) or 'none'} (a key=value is read as YAML: quote an id like 001, \"case='001'\")")
    case = use_cases[config.case]
    # A harness skips a skill whose frontmatter it cannot parse, and harnesses parse differently.
    plugins.skill_frontmatter(case.skill.read_text(encoding="utf-8"))
    task_code_hash, benchmark_version = plugins.task_code_hash(config.task), plugins.benchmark_version()
    label = f"{config.task} · {case.id} · {config.harness} · {config.model.value}"
    done = finished(config.task, task_code_hash, benchmark_version, case.id, config.harness, config.model.value)
    if done >= config.repeats:
        print(f"{label}: {done} finished run(s) of task code {task_code_hash} and benchmark version {benchmark_version}, {config.repeats} wanted")
        return 0
    plugins.env_fetch(case.env)
    result = run_use_case(config, task_code_hash, benchmark_version, case)
    print(
        f"{label}: {outcome(result.result)} · {result.efficiency['seconds']['total']:.1f}s · ${result.efficiency['cost_usd']:.4f}"
        + ("" if outcome(result.result) == "right" else f" · {result.result['error'] if result.result['check'] is None else result.result['check']['reason']}"),
        flush=True,
    )
    return 1 if result.result["error"] is not None else 0


if __name__ == "__main__":
    sys.exit(main(load_config(RunConfig, [str(HERE / "config.yaml"), *sys.argv[1:]])))
