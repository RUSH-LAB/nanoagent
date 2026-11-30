"""Step 2: one run. One harness, on one model, works one case of a plugin's task once; the run pins
the case's right answer, profiles the harness to one standard, and checks its answer with the
plugin's verifier.

The case is one input of a plugin's task, from the cases file, which says whether it is to be
answered or refused. The run unpacks the plugin from its package in tasks/<plugin>/ (package.tar.gz,
checked against the SHA-256 in package.json) into its own folder, and readies its Python
environment: setup, before any clock starts. The task's manifest decides how the case is pinned
(`reference_tool`): an agent or decide task's reference tool, or a tool task's reference tool or
else its one tool, pins the answer; an agent task with no reference pins nothing, and the verifier
judges the output with reference None. Whether a case is answered or refused is the plugin's call:
the pinning tool answers a case to answer, and rejects a case to refuse with an error holding the
text the cases file names (`reference_error`). A case to answer it cannot answer, a case to refuse it
answers, or a rejection for any other reason (an outage, say) fails the run, so no fault passes as a
refusal; a case with no tool to pin it is taken as the cases file says. Run by step 3, the case comes
pinned (`pinned`), once for every harness. Every harness (Claude Code, Codex, Hermes, PI, DeepSeek
Harness) gets the case's prompt and its own tools, and writes its answer to answer.json in its
workspace. How each harness starts is the config's `harnesses` table; every harness reaches its
model through the config's one OpenRouter endpoint (`openrouter`), so pointing that at another server
(a mock of OpenRouter, say) moves every harness with it. The plugin's verifier judges the answer
against the pinned one; a case to refuse is right when refused.

Setup that fails (unpacking, the plugin's environment, the reference, launching the harness) fails
the run with no result. Once the harness has its work, the run always has a result: a harness that
fails, for any harness and any reason (its provider refusing a request, its runner crashing, the
timeout), is recorded wrong with its `error`, its latency and whatever it measured before it failed
(the steps it finished), and the run exits 1.

The profile's figures, measured alike for every harness:
  * End-to-End Latency: this process's clock, from giving the harness its work to having its answer.
  * Model Time: the time a model call is in flight. Tool Time: the time at least one tool runs, so
    tools running together count once. Overhead: the rest of the latency (starting the harness, its
    own work, the relay). These come from the harness's standard profile (nanoagent.profiler's
    RunProfile: each step's model calls and tool calls), which every harness's runner records from
    the harness's events. A harness whose runner reports no such
    profile fails the run.
  * Input Tokens: every token sent to the model, cached or not (cache reads and writes broken out).
    Output Tokens: every token generated (reasoning broken out). Both as the harness accounts them,
    calls it makes outside its steps included.
  * Cost: those tokens at the config's prices for the run's model (uncached input, cache reads, cache
    writes and output each at its own), alike for every harness; the harness's own figures
    (its cost, and its own clock where it has one) are kept as `reported`.
  * CPU seconds: the CPU time the run's processes used while the harness worked, which shows when
    runs side by side (step 3) competed for the machine."""

import asyncio
import hashlib
import io
import json
import logging
import os
import resource
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import traceback
import uuid
from collections.abc import Iterator
from contextlib import AsyncExitStack, contextmanager, redirect_stderr
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

from omegaconf import MISSING
from slimconfig import Config, Layout, Output, Run, Workspace, build_output, load_output, output_schema

from step2_coding_environment import coding_environment, fetch_npm, npm_package_cache

from nanoagent.benchmark.answer import read_answer
from nanoagent.benchmark.cases import CaseSet, Refusal, pin, reference_tool
from nanoagent.harness.base import RunnerError, RunnerRequest, RunnerResult
from nanoagent.harness.subprocess import SubprocessRunner
from nanoagent.plugin import load_manifest, sandbox
from nanoagent.plugin.python import PluginPython, plugin_python
from nanoagent.plugin.verifier import verify_task
from nanoagent.profiler import accumulate_usage, normalize_usage
from nanoagent.trajectory.atif import AtifTrajectory, to_atif

# How a plugin's Python environment is readied, from its uv.lock, and the hosts uv may reach for it.
SYNC = ("uv", "sync", "--frozen", "--no-dev")
SYNC_TIMEOUT = 600.0
INSTALL_HOSTS = ("pypi.org", "files.pythonhosted.org", "github.com", "codeload.github.com", "media.githubusercontent.com")

# The benchmark's plugins: tasks/<plugin>/package.tar.gz, and package.json with its version and SHA-256.
TASKS = Path(__file__).resolve().parents[3] / "tasks"


class Harness(Enum):
    CLAUDE = "claude"
    CODEX = "codex"
    HERMES = "hermes"
    PI = "pi"
    DSH = "dsh"


class Model(Enum):
    """The models a run may use, by OpenRouter id: each needs its prices in the config."""

    DEEPSEEK_V4_FLASH = "deepseek/deepseek-v4-flash-0731"


class Option(Enum):
    """The runner options a harness may set; every runner also gets the run's model and its route to
    OpenRouter (provider, base_url and api_key_env)."""

    PACKAGE = "package"
    TOOLS = "tools"
    SANDBOX = "sandbox"
    THINKING_LEVEL = "thinking_level"


@dataclass
class OpenRouter(Config):
    """Where every harness reaches its model: OpenRouter's API root (its OpenAI-compatible API, which
    Claude Code is given as the same server's Anthropic-compatible API), and the variable in this
    process's environment that holds the key, so the key never lands in the run's config.yaml."""

    base_url: str = MISSING
    api_key_env: str = MISSING


@dataclass
class Prices(Config):
    """USD per million tokens: input sent uncached, input read from the provider's cache, input
    written to it, and output."""

    input: float = MISSING
    cached_input: float = MISSING
    cache_write: float = MISSING
    output: float = MISSING


@dataclass
class HarnessConfig(Config):
    """A coding harness's runner command, relative to nanoagent/, and its options."""

    command: list[str] = MISSING
    options: dict[Option, str] = MISSING


@dataclass
class Cases(Output, CaseSet):
    """One task of one plugin, and its inputs: to answer, and to refuse (nanoagent.benchmark.cases.CaseSet)."""


@dataclass
class Pinned(Output):
    """A case pinned once for every harness (step 3): the pinning tool's answer, or for a case to refuse
    its rejection."""

    case: str
    reference: dict[str, Any] | None
    reference_error: str | None


@dataclass
class SingleRunConfig(Config):
    cases: Cases = MISSING
    case: str = MISSING
    harness: Harness = MISSING
    model: Model = MISSING
    openrouter: OpenRouter = field(default_factory=OpenRouter)
    # Prices by model. The run's cost is its tokens at its model's prices, the same for every harness.
    prices: dict[Model, Prices] = MISSING
    # The coding agent's prompt, with {description}, {context}, {arguments}, {input_schema} and
    # {output_schema} and {workspace} filled in for the case.
    prompt: str = MISSING
    # Seconds the harness, and the reference tool, may take before the run fails.
    timeout: float = MISSING
    # Seconds setup may take, before any clock starts: fetching a harness's pinned npx package, and
    # readying the plugin's Python environment.
    npm_timeout: float = MISSING
    sync_timeout: float = MISSING
    harnesses: dict[Harness, HarnessConfig] = MISSING
    # Where Step 3 warmed the pinned npm packages, if it started this attempt.
    batch_runs: str | None = None
    # The case as step 3 pinned it for every harness (a Pinned file); null to pin it here.
    pinned: str | None = None
    # Whether the harness's runner stays in this process's group, which step 3 kills whole once the run
    # ends; alone, the runner gets a group of its own, killed whole when it is stopped.
    inherit_process_group: bool = False


@dataclass
class Case:
    id: str
    # The plugin's folder, its agent task and the case's input.
    plugin: str
    task: str
    arguments: dict[str, Any]
    prompt: str


@dataclass
class SingleRun(Output):
    harness: str
    model: str
    # The OpenRouter endpoint the harness reached its model through.
    base_url: str
    plugin: str
    task: str
    plugin_version: str
    case: str
    arguments: dict[str, Any]
    # answer, or refuse: what the right outcome of the case is; and whether the harness's was right,
    # with the verifier's word on its answer.
    expected: str
    correct: bool
    verdict: str
    # The benchmark's figures (see the module's docstring).
    latency_seconds: float
    model_seconds: float
    tools_seconds: float
    overhead_seconds: float
    input_tokens: int
    output_tokens: int
    cost: float
    # Their breakdown: input read from and written to the cache, reasoning within the output; the
    # first token since the harness started (null when it streams none) and the time spent streaming.
    cached_input_tokens: int
    cache_write_tokens: int
    reasoning_tokens: int
    ttft_seconds: float | None
    generation_seconds: float | None
    cpu_seconds: float
    steps: int
    model_calls: int
    tool_calls: int
    stop_reason: str
    # The harness's last reply, as text.
    answer: str
    # The task's output it gave (answer.json); null when it refused or failed.
    output: dict[str, Any] | None
    # Why it refused the case; null when it answered or failed.
    refused: str | None
    # What failed, when it neither answered nor refused.
    error: str | None
    # The right answer, as the reference tool pinned it; null for a case to refuse.
    reference: dict[str, Any] | None
    # The harness's standard profile: every step's model calls and tool calls, on its own clock.
    profile: dict[str, Any]
    # What the harness reports of itself (its cost, its own clock); null when it reports nothing.
    reported: dict[str, Any] | None
    # Every progress event but streamed text, stamped with seconds since the harness got its work.
    timeline: list[dict[str, Any]]


@dataclass
class SingleRunLayout(Layout):
    result: SingleRun
    messages: AtifTrajectory
    # The plugin, unpacked from its package; and the harness's own work, whatever files it writes.
    plugin: Workspace
    workspace: Workspace


@dataclass
class Work:
    """What a harness did with the case, before it is put in the standard's terms."""

    seconds: float
    cpu_seconds: float
    profile: dict[str, Any]
    timeline: list[dict[str, Any]]
    stop_reason: str
    answer: str
    output: dict[str, Any] | None
    refused: str | None
    error: str | None
    messages: AtifTrajectory


class Timed:
    """``runner`` working one prompt, timed on one outside clock, its progress events stamped on it and
    its conversation kept as it reports it: the prompt, each tool call with its output, its answer."""

    def __init__(self, runner: SubprocessRunner, prompt: str) -> None:
        self.runner = runner
        self.prompt = prompt
        self.result: RunnerResult | None = None
        # The version the harness reported, once it reports one.
        self.version: str | None = None
        # Whether the harness got its work: from then on, its failure is the run's result.
        self.started = False
        self.seconds = 0.0
        self.cpu_seconds = 0.0
        self.timeline: list[dict[str, Any]] = []
        self.messages: list[dict[str, Any]] = [{"role": "system", "content": ""}, {"role": "user", "content": prompt}]

    async def run(self, workspace: Path) -> RunnerResult:
        started = time.monotonic()
        used = cpu()
        self.started = True

        def stamped(event: dict[str, Any]) -> None:
            if event["type"] != "delta":
                self.timeline.append({"t": time.monotonic() - started, **event})
            if event["type"] == "tool":
                call = {"id": event["id"], "type": "function", "function": {"name": event["name"], "arguments": event["arguments"]}}
                self.messages += [
                    {"role": "assistant", "content": "", "tool_calls": [call]},
                    {"role": "tool", "tool_call_id": event["id"], "content": event["output"]},
                ]

        try:
            self.result = await self.runner.run(RunnerRequest(input=self.prompt, instructions="", workspace=str(workspace)), stamped)
        except RunnerError as failure:
            self.version = failure.version
            raise
        finally:
            self.seconds = time.monotonic() - started
            self.cpu_seconds = cpu() - used
        self.version = self.result.version
        self.messages.append({"role": "assistant", "content": self.result.answer})
        return self.result

    def trajectory(self, model: str) -> AtifTrajectory:
        """The conversation in ATIF; a run that failed has no usage or cost of its own."""
        result = self.result
        value = to_atif(
            self.messages,
            usage=result.usage if result is not None else {},
            cost=result.cost if result is not None else 0.0,
            stop_reason="answer" if result is not None and result.error is None else "error",
            session_id=uuid.uuid4().hex,
            harness=self.runner.name,
            harness_version=self.version,
            model=model,
        )
        return AtifTrajectory.from_dict(value)


@contextmanager
def harness_runner(config: SingleRunConfig, workspace: Path) -> Iterator[SubprocessRunner]:
    """Launch the coding harness inside the benchmark's workspace sandbox."""
    harness = config.harness
    if harness not in config.harnesses:
        raise ValueError(f"the config's harnesses table has no {harness.value}")
    settings = config.harnesses[harness]
    key = config.openrouter.api_key_env
    options: dict[str, Any] = {"model": config.model.value, "provider": "openrouter", "base_url": config.openrouter.base_url, "api_key_env": key}
    options |= {option.value: value for option, value in settings.options.items()}
    package = options.get(Option.PACKAGE.value)
    cache = npm_package_cache(Path(config.batch_runs), package) if package and config.batch_runs is not None else None
    with coding_environment(workspace, credential_names={key}, npm_cache=cache) as (prefix, env):
        if package and cache is None:
            fetch_npm(package, prefix, {name: value for name, value in env.items() if name != key}, cwd=workspace, timeout=config.npm_timeout)
        if harness is Harness.DSH and Option.SANDBOX.value in options:
            env["DSH_PERMISSION_MODE"] = options.pop(Option.SANDBOX.value)
        command = []
        for part in settings.command:
            path = Path(part)
            command.append(str(path.absolute()) if path.parent != Path(".") and path.is_file() else part)
        runner = SubprocessRunner(
            harness.value,
            command,
            cwd=workspace,
            options=options,
            launch_prefix=prefix,
            env=env,
            inherit_process_group=config.inherit_process_group,
        )
        available, reason = runner.availability()
        if not available:
            raise RuntimeError(reason)
        yield runner


async def harness_work(config: SingleRunConfig, case: Case, workspace: Path) -> Work:
    """A coding harness given the case's prompt, answering in answer.json."""
    timed: Timed | None = None
    try:
        async with AsyncExitStack() as stack:
            runner = stack.enter_context(harness_runner(config, workspace))
            stack.push_async_callback(runner.aclose)
            timed = Timed(runner, case.prompt)
            await asyncio.wait_for(timed.run(workspace), config.timeout)
        result = timed.result
        if result.profile is None:
            raise RuntimeError(f"{config.harness.value}'s runner reports no profile, so the run cannot be profiled")
    except Exception as failure:
        if timed is None or not timed.started:
            raise  # the harness never got its work: setup failed
        traceback.print_exc()
        timeout = isinstance(failure, TimeoutError)
        error = f"timed out after {config.timeout:g} s" if timeout else described(failure)
        return Work(
            seconds=timed.seconds,
            cpu_seconds=timed.cpu_seconds,
            profile=finished_steps(timed.timeline, timed.seconds),
            timeline=timed.timeline,
            stop_reason="timeout" if timeout else "error",
            answer="",
            output=None,
            refused=None,
            error=error,
            messages=timed.trajectory(config.model.value),
        )
    output, refused, failure = read_answer(workspace) if result.error is None else (None, None, None)
    return Work(
        seconds=timed.seconds,
        cpu_seconds=timed.cpu_seconds,
        profile=dict(result.profile),
        timeline=timed.timeline,
        stop_reason=result.stop_reason,
        answer=result.answer,
        output=output,
        refused=refused,
        error=result.error or failure,
        messages=timed.trajectory(config.model.value),
    )


def unpack(plugin: str, folder: Path) -> str:
    """Unpack tasks/<plugin>/package.tar.gz into ``folder`` after checking its SHA-256; its version."""
    source = TASKS / plugin
    recorded = json.loads((source / "package.json").read_text(encoding="utf-8"))
    package = (source / "package.tar.gz").read_bytes()
    if hashlib.sha256(package).hexdigest() != recorded["sha256"]:
        raise RuntimeError(f"{plugin} {recorded['version']}'s package does not match the SHA-256 in its package.json")
    with tarfile.open(fileobj=io.BytesIO(package), mode="r:gz") as archive:
        tops = {Path(member.name).parts[0] for member in archive.getmembers()}
        if tops != {plugin}:
            raise RuntimeError(f"{plugin}'s package holds {sorted(tops)}, not the one folder {plugin}")
        archive.extractall(folder, filter="data")
    return recorded["version"]


def isolate() -> PluginPython:
    """Configure the sandbox plugin tools run in, on this platform; the Python they run on."""
    kind = {"darwin": "seatbelt", "linux": "bwrap"}.get(sys.platform)
    if kind is None:
        raise RuntimeError(f"benchmark isolation is unsupported on {sys.platform}")
    python = plugin_python(sys.executable)
    if kind == "bwrap" and Path(sys._base_executable).parent.parent.is_symlink() and "UV_PYTHON_INSTALL_DIR" not in os.environ:
        # uv-managed venvs may use a version alias as well as the resolved runtime prefix.
        managed = Path(subprocess.check_output(["uv", "python", "dir"], text=True).strip())
        if python.prefix.is_relative_to(managed):
            os.environ["UV_PYTHON_INSTALL_DIR"] = str(managed)
    sandbox.configure(kind, python)
    return python


@contextmanager
def prepared_plugin(source: Path, python: PluginPython, timeout: float) -> Iterator[Path]:
    """Install outside the checkout so uv cannot discover the benchmark's parent project."""
    with tempfile.TemporaryDirectory(prefix="nanoagent-benchmark-plugin-") as directory:
        root = Path(directory).resolve() / source.name
        shutil.copytree(source, root, symlinks=True)
        sync = [*SYNC, "--python", str(python.executable), "--quiet"]
        with sandbox.launch(sync, root=root, env={}, writable=[root], hosts=INSTALL_HOSTS) as (argv, env):
            subprocess.run(argv, cwd=root, env=env, check=True, timeout=timeout)
        yield root


def judge(manifest, task, case: Case, work: Work, reference: dict[str, Any] | None, refuse: bool, workspace: Path) -> tuple[bool, str]:
    """Whether the harness's outcome was right, and why."""
    if work.error is not None:
        return False, work.error
    if refuse:
        return (True, f"refused: {work.refused}") if work.refused else (False, "did not refuse a case to refuse")
    if work.refused:
        return False, f"refused a case to answer: {work.refused}"
    if work.output is None:
        return False, "did not submit an answer"
    try:
        build_output(work.output, task.output_type)
    except (TypeError, ValueError) as error:
        return False, f"invalid answer: {error}"
    verdict = verify_task(manifest, task.id, case.arguments, work.output, reference, workspace)
    return verdict.valid, verdict.message


@contextmanager
def logged():
    """Everything a step writes into its run.log, as slimconfig puts its stdout there: stderr, every
    logged warning and, when the step fails, its traceback."""
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
    logging.getLogger().addHandler(handler)
    try:
        with redirect_stderr(sys.stdout):
            try:
                yield
            except BaseException:
                traceback.print_exc()
                raise
    finally:
        logging.getLogger().removeHandler(handler)


def described(failure: BaseException) -> str:
    """A failure as the run's error: its type, and its message when it has one."""
    return f"{type(failure).__name__}: {failure}" if str(failure) else type(failure).__name__


def finished_steps(timeline: list[dict[str, Any]], seconds: float) -> dict[str, Any]:
    """A failed harness's profile: the steps it reported finished before it failed, as RunProfile's
    dict gives them (a step under way when it failed is not among them, so its time is overhead)."""
    steps = [event["metrics"] for event in timeline if event["type"] == "step"]
    usage: dict[str, int] = {}
    for step in steps:
        accumulate_usage(usage, step["usage"])
    model_s = sum(step["model_s"] for step in steps)
    tools_s = sum(step["tools_s"] for step in steps)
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


def api_key(config: SingleRunConfig) -> str:
    """The OpenRouter key, from the variable the config names."""
    value = os.environ.get(config.openrouter.api_key_env)
    if not value:
        raise ValueError(f"{config.harness.value} needs {config.openrouter.api_key_env} set")
    return value


def cost(tokens: dict[str, int], prices: Prices) -> float:
    """USD for the run's tokens at its model's prices: cache reads and writes are within the input."""
    uncached = tokens["prompt_tokens"] - tokens["cached_tokens"] - tokens["cache_write_tokens"]
    if uncached < 0:
        raise ValueError(f"the run's cache reads and writes exceed its input tokens: {tokens}")
    return (
        uncached * prices.input
        + tokens["cached_tokens"] * prices.cached_input
        + tokens["cache_write_tokens"] * prices.cache_write
        + tokens["completion_tokens"] * prices.output
    ) / 1e6


def cpu() -> float:
    """CPU seconds this process and its ended children have used."""
    own, children = resource.getrusage(resource.RUSAGE_SELF), resource.getrusage(resource.RUSAGE_CHILDREN)
    return own.ru_utime + own.ru_stime + children.ru_utime + children.ru_stime


class SingleRunner(Run):
    """Pin the case's answer, run the harness on it, profile it and judge its answer."""

    config: SingleRunConfig
    layout: SingleRunLayout

    def main(self) -> int:
        with logged():
            return self.work()

    def work(self) -> int:
        config = self.config
        arguments, refusal = config.cases.case(config.case)
        if config.model not in config.prices:
            raise ValueError(f"the config's prices table has no {config.model.value}")
        api_key(config)
        python = isolate()
        version = unpack(config.cases.plugin, Path(self.layout.plugin))
        with prepared_plugin(Path(self.layout.plugin, config.cases.plugin), python, config.sync_timeout) as folder:
            return self.run_case(folder, version, arguments, refusal)

    def run_case(self, folder: Path, version: str, arguments: dict[str, Any], refusal: Refusal | None) -> int:
        config = self.config
        refuse = refusal is not None
        manifest = load_manifest(folder)
        task = manifest.task(config.cases.task)
        tool = reference_tool(task)
        if config.pinned is not None:
            # Pinned once by step 3, so every harness is judged against the same answer.
            pinned_case = load_output(config.pinned, Pinned)
            if pinned_case.case != config.case:
                raise ValueError(f"{config.pinned} pins {pinned_case.case}, not {config.case}")
            reference = pinned_case.reference
        else:
            reference, _ = asyncio.run(pin(manifest, tool, arguments, refusal, config.timeout))
        workspace = Path(self.layout.workspace).resolve()
        case = Case(
            id=config.case,
            plugin=str(folder),
            task=task.id,
            arguments=arguments,
            prompt=config.prompt.format(
                description=task.description,
                context=config.cases.context.strip(),
                arguments=json.dumps(arguments, indent=2),
                input_schema=json.dumps(output_schema(task.input_type), indent=2),
                output_schema=json.dumps(output_schema(task.output_type), indent=2),
                workspace=workspace,
            ),
        )
        work = asyncio.run(harness_work(config, case, workspace))
        correct, verdict = judge(manifest, task, case, work, reference, refuse, workspace)
        own = dict(work.profile)
        reported = own.pop("reported", None)
        usage = normalize_usage(own["usage"])
        tokens = {
            name: usage.get(name, 0) for name in ("prompt_tokens", "completion_tokens", "cached_tokens", "cache_write_tokens", "reasoning_tokens")
        }
        steps = own["steps"]
        self.layout.result = run = SingleRun(
            harness=config.harness.value,
            model=config.model.value,
            base_url=config.openrouter.base_url,
            plugin=config.cases.plugin,
            task=task.id,
            plugin_version=version,
            case=case.id,
            arguments=arguments,
            expected="refuse" if refuse else "answer",
            correct=correct,
            verdict=verdict,
            latency_seconds=work.seconds,
            model_seconds=own["model_s"],
            tools_seconds=own["tools_s"],
            overhead_seconds=max(0.0, work.seconds - own["model_s"] - own["tools_s"]),
            input_tokens=tokens["prompt_tokens"],
            output_tokens=tokens["completion_tokens"],
            cost=cost(tokens, config.prices[config.model]),
            cached_input_tokens=tokens["cached_tokens"],
            cache_write_tokens=tokens["cache_write_tokens"],
            reasoning_tokens=tokens["reasoning_tokens"],
            ttft_seconds=own["ttft_s"],
            generation_seconds=own["generation_s"],
            cpu_seconds=work.cpu_seconds,
            steps=len(steps),
            model_calls=sum(len(step["model_calls"]) for step in steps),
            tool_calls=sum(len(step["tool_calls"]) for step in steps),
            stop_reason=work.stop_reason,
            answer=work.answer,
            output=work.output,
            refused=work.refused,
            error=work.error,
            reference=reference,
            profile=own,
            reported=reported,
            timeline=work.timeline,
        )
        self.layout.messages = work.messages
        print(
            f"{run.harness} · {run.case}: {'right' if run.correct else 'wrong'} · latency {run.latency_seconds:.1f}s"
            f" · model {run.model_seconds:.1f}s · tools {run.tools_seconds:.1f}s · overhead {run.overhead_seconds:.1f}s"
            f" · {run.input_tokens:,} in / {run.output_tokens:,} out · ${run.cost:.4f} · cpu {run.cpu_seconds:.1f}s"
        )
        if not run.correct:
            print(f"{run.harness} · {run.case}: {run.verdict}")
        # A failed run keeps its result, and fails.
        return 1 if run.error else 0


if __name__ == "__main__":
    SingleRunner().run()
