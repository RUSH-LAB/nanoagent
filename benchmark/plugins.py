"""The tasks and the student plugins they are made from: loading a plugin, its cases, its Python environment,
its sandbox, its tools and its verifier; and reading a task.

A plugin's source is submissions/<plugin>/, the student's code unchanged, and its make-time cases are
cases/<plugin>.json. Both are read only at make time (make_cases.py). A task, tasks/<plugin>/, is what a run
reads, and nothing else (see :func:`use_cases`). Making a case copies the source out of the checkout, readies its
Python environment (``uv sync`` from its uv.lock, in the sandbox) and loads its manifest. The
plugins were written for the plugin host this benchmark split from, so their files carry that
host's name (:data:`LEGACY`): the manifest file, its ``spec`` and the type tags naming the spec's
classes, which are read here as this module's.

Every process a plugin brings (its MCP server, its verifier, the ``uv sync`` that installs it) runs
in macOS's seatbelt (``sandbox-exec``): it reads the system, the Python plugins run on and the
plugin's own folder, writes only the folders it is given, sees no other process, and reaches the
network only through an HTTPS proxy that lets through the hosts the plugin declared.

A verifier is plain code, never a model. Each call runs in a fresh process in the sandbox, with
networking and process launching disabled and only :data:`ALLOWED_IMPORTS` importable, twice: two
different verdicts fail the run.
"""

from __future__ import annotations

import ast
import contextvars
import dataclasses
import enum
import hashlib
import importlib.util
import ipaddress
import json
import math
import os
import re
import select
import shutil
import socket
import socketserver
import stat
import subprocess
import sys
import tempfile
import threading
import tomllib
from collections.abc import Iterator, Sequence
from contextlib import AsyncExitStack, contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import anyio
import yaml
import anyio.to_thread
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.types import TextContent
from omegaconf import MISSING
from slimconfig import Config, Output, build_output, load_config, output_schema

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / "tasks"
SUBMISSIONS = ROOT / "submissions"
CASES = ROOT / "cases"
# The name the plugins in submissions/ were made under, the only place it is written.
LEGACY = "nanoagent"
MANIFEST = f"{LEGACY}.yaml"
SPEC = f"{LEGACY}.plugin/v0001"
# A manifest's type tags name the spec's classes under LEGACY_TAG; they are this module's.
LEGACY_TAG = f"{LEGACY}.plugin.v0001."
# The host's older manifest format names the same classes under OLDER_TAG and has no spec line; it is read as
# SPEC. A manifest in neither format fails.
OLDER_TAG = f"{LEGACY}.plugin.manifest."
TAG = f"{__name__}."
CONTRACT = "contract.py"
REQUIRED = (MANIFEST, CONTRACT, "pyproject.toml", "uv.lock", ".env", "verifier/__init__.py")
# How a plugin's Python environment is readied, and the hosts uv may reach for it.
SYNC = ("uv", "sync", "--frozen", "--no-dev")
INSTALL_HOSTS = ("pypi.org", "files.pythonhosted.org", "github.com", "codeload.github.com", "media.githubusercontent.com")
# The one folder a plugin may write to (its `filesystem: write: [workspace]` permission).
WORKSPACE_ENV = f"{LEGACY.upper()}_WORKSPACE"
# What make_cases.py loads into a plugin's server to trace what a call reads.
TRACER = Path(__file__).resolve().parent / "tracer"
VERIFIER_TIMEOUT = 60.0
ANSWER_MAX_BYTES = 1 << 20


class PluginError(ValueError):
    def __init__(self, root: Path, violations: list[str]) -> None:
        super().__init__(f"plugin {root} breaks the plugin rules:\n" + "\n".join(f"  - {violation}" for violation in violations))


# ---------------------------------------------------------------------------------------------------
# The manifest: the spec's classes (the manifest's tags name them) and the loaded plugin.


class Status(enum.Enum):
    READY = "ready"
    IN_DEVELOPMENT = "in-development"


class Runner(enum.Enum):
    TOOL = "tool"
    AGENT = "agent"
    DECIDE = "decide"


class RuntimeType(enum.Enum):
    MCP_STDIO = "mcp_stdio"


class WriteScope(enum.Enum):
    WORKSPACE = "workspace"


@dataclass
class RuntimeConfig(Config):
    type: RuntimeType = MISSING
    command: list[str] = MISSING


@dataclass
class NetworkConfig(Config):
    hosts: list[str] = MISSING


@dataclass
class FilesystemConfig(Config):
    write: list[WriteScope] = MISSING


@dataclass
class PermissionsConfig(Config):
    network: NetworkConfig = field(default_factory=NetworkConfig)
    filesystem: FilesystemConfig = field(default_factory=FilesystemConfig)


@dataclass
class ToolConfig(Config):
    description: str = MISSING


@dataclass
class TaskConfig(Config):
    description: str = MISSING
    runner: Runner = MISSING
    tools: list[str] = MISSING
    # The tool whose output is pinned as the task's ground truth, or null.
    reference: str | None = MISSING
    instructions: str = MISSING


@dataclass
class ManifestConfig(Config):
    """The manifest; each plugin's file fills a subclass adding ``tools: dict[contract.Tool, ToolConfig]``
    and ``tasks: dict[contract.Task, TaskConfig]``."""

    id: str = MISSING
    name: str = MISSING
    version: str = MISSING
    status: Status = MISSING
    spec: str = MISSING
    runtime: RuntimeConfig = field(default_factory=RuntimeConfig)
    permissions: PermissionsConfig = field(default_factory=PermissionsConfig)


@dataclass(frozen=True)
class ToolDefinition:
    name: str
    description: str
    input_class: str
    output_class: str
    input: dict[str, Any]  # its JSON Schema
    output: dict[str, Any]
    input_type: type
    output_type: type


@dataclass(frozen=True)
class TaskDefinition:
    id: str
    description: str
    runner: str  # tool, agent or decide
    tools: tuple[str, ...]
    reference: str | None
    instructions: str
    input_class: str
    output_class: str
    input_type: type
    output_type: type


@dataclass(frozen=True)
class PluginManifest:
    root: Path
    id: str
    version: str
    command: tuple[str, ...]
    hosts: tuple[str, ...]
    env: tuple[str, ...]
    tools: tuple[ToolDefinition, ...]
    tasks: tuple[TaskDefinition, ...]

    def task(self, task_id: str) -> TaskDefinition:
        for task in self.tasks:
            if task.id == task_id:
                return task
        raise KeyError(f"unknown task {task_id!r} (available: {', '.join(task.id for task in self.tasks) or 'none'})")

    def tool(self, name: str) -> ToolDefinition:
        for tool in self.tools:
            if tool.name == name:
                return tool
        raise KeyError(f"unknown tool {name!r}")


# Every contract is the one module `contract` while it loads, so two plugins never load at once.
_LOADING = threading.Lock()


def load_manifest(source: Path) -> PluginManifest:
    """Load the plugin folder ``source``, or raise :class:`PluginError` naming every broken rule."""
    root = Path(source).resolve()
    violations = [f"missing {name}" for name in REQUIRED if not (root / name).is_file()]
    if violations:
        raise PluginError(root, violations)
    env = tuple(line.strip() for line in (root / ".env").read_text(encoding="utf-8").splitlines() if line.strip() and not line.startswith("#"))
    violations += verifier_problems(root / "verifier")
    spec = importlib.util.spec_from_file_location("contract", root / CONTRACT)
    contract = importlib.util.module_from_spec(spec)
    text = (root / MANIFEST).read_text(encoding="utf-8")
    if OLDER_TAG in text:
        if LEGACY_TAG in text or re.search(r"^spec:", text, re.M):
            raise PluginError(root, [*violations, f"{MANIFEST} mixes the older manifest format ({OLDER_TAG}*) with {SPEC}"])
        # Its top-level `nanoagent:` line pins the host's version, which no field holds.
        text = re.sub(rf"^{LEGACY}:.*\n", "", text, count=1, flags=re.M).lstrip("\n")
        header, _, rest = text.partition("\n")
        text = f"{header}\nspec: {SPEC}\n{rest}".replace(OLDER_TAG, LEGACY_TAG)
    text = text.replace(LEGACY_TAG, TAG)
    with _LOADING, tempfile.TemporaryDirectory(prefix="taskbench-manifest-") as folder:
        previous = sys.modules.get("contract")
        sys.modules["contract"] = contract
        try:
            spec.loader.exec_module(contract)
            tables = {name: getattr(contract, name, None) for name in ("TOOLS", "TASKS")}
            if not all(isinstance(table, dict) for table in tables.values()):
                raise PluginError(root, [*violations, f"{CONTRACT} declares no TOOLS and TASKS tables"])
            typed = Path(folder) / MANIFEST
            typed.write_text(text, encoding="utf-8")
            schema = dataclasses.make_dataclass(
                "PluginManifestConfig",
                [("tools", dict[contract.Tool, ToolConfig], MISSING), ("tasks", dict[contract.Task, TaskConfig], MISSING)],
                bases=(ManifestConfig,),
                module=__name__,
            )
            config = load_config(schema, [str(typed)])
        finally:
            if previous is None:
                sys.modules.pop("contract", None)
            else:
                sys.modules["contract"] = previous
    if config.spec != SPEC:
        violations.append(f"{MANIFEST} spec {config.spec!r} is not {SPEC}")
    if violations:
        raise PluginError(root, violations)
    tools = []
    for key, entry in config.tools.items():
        given, output = tables["TOOLS"][key]
        tools.append(ToolDefinition(key.value, entry.description.strip(), given.__name__, output.__name__, output_schema(given), output_schema(output), given, output))
    tasks = []
    for key, task in config.tasks.items():
        entry = tables["TASKS"][key]
        # The host's older contract maps a task to its input class alone: the answer is the agent's files.
        given, output = (entry, NoAnswer) if isinstance(entry, type) else entry
        tasks.append(
            TaskDefinition(
                key.value, task.description.strip(), task.runner.value, tuple(task.tools), task.reference, task.instructions.strip(),
                given.__name__, output.__name__, given, output,
            )
        )
    return PluginManifest(
        root=root,
        id=config.id,
        version=config.version.strip(),
        command=tuple(config.runtime.command),
        hosts=tuple(config.permissions.network.hosts),
        env=env,
        tools=tuple(tools),
        tasks=tuple(tasks),
    )


# ---------------------------------------------------------------------------------------------------
# The verifier's rules, read from its source before anything runs.

# Pure, deterministic standard-library modules: no clock, randomness, environment, network or processes.
ALLOWED_IMPORTS = frozenset(
    {
        "__future__", "collections", "dataclasses", "decimal", "difflib", "enum", "fractions", "functools", "hashlib",
        "itertools", "json", "math", "operator", "pathlib", "re", "statistics", "string", "textwrap", "typing", "unicodedata",
    }
)
# Builtins that load or run code, reach hidden state, or read the terminal.
FORBIDDEN_NAMES = frozenset({"__import__", "breakpoint", "compile", "delattr", "eval", "exec", "getattr", "globals", "input", "locals", "open", "setattr", "vars"})
# Attributes that write files, or reach a module an allowed one imported (`pathlib.os`).
FORBIDDEN_ATTRIBUTES = frozenset(
    {
        "builtins", "chmod", "hardlink_to", "mkdir", "os", "rename", "rmdir", "shutil", "socket", "subprocess", "symlink_to",
        "sys", "touch", "unlink", "write_bytes", "write_text",
    }
)
SIGNATURES = {"verify_input": 2, "verify_output": 4, "verify_task": 5}
# The host's older verify_task interfaces, read by name and nothing else: OLDER_TASK judges the agent's workspace
# files (no output argument), TRACED_TASK also takes the agent's action trace (it reads the agent's own trace
# file, so it is given none). Either may return a verdict string, "PASS" or "FAIL\n<errors>".
OLDER_TASK = ("task", "arguments", "reference", "workspace")
TRACED_TASK = ("task", "arguments", "reference", "workspace", "action_trace")
# TOOLS_TASK takes the task's tools, the case input and the answer as plain JSON, and a context holding the
# workspace and the reference.
TOOLS_TASK = ("task", "tools", "inputs", "output", "ctx")


def _second_argument(folder: Path, function: str) -> str | None:
    """The name of the verifier package's ``function``'s second argument."""
    tree = ast.parse((folder / "__init__.py").read_text(encoding="utf-8"))
    found = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == function]
    names = [arg.arg for arg in found[0].args.posonlyargs + found[0].args.args] if found else []
    return names[1] if len(names) > 1 else None


def reads_reference(folder: Path) -> bool:
    """Whether the verifier package's verify_task reads its reference argument at all."""
    tree = ast.parse((folder / "__init__.py").read_text(encoding="utf-8"))
    [found] = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "verify_task"]
    names = [arg.arg for arg in found.args.posonlyargs + found.args.args]
    return "reference" in names and any(isinstance(node, ast.Name) and node.id == "reference" for statement in found.body for node in ast.walk(statement))


def task_interface(folder: Path) -> str:
    """Which verify_task the verifier package defines: "current" (task, arguments, output, reference,
    workspace), "older" (OLDER_TASK), "traced" (TRACED_TASK) or "tools" (TOOLS_TASK)."""
    tree = ast.parse((folder / "__init__.py").read_text(encoding="utf-8"))
    [found] = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "verify_task"]
    names = tuple(arg.arg for arg in found.args.posonlyargs + found.args.args)
    return {OLDER_TASK: "older", TRACED_TASK: "traced", TOOLS_TASK: "tools"}.get(names, "current")


def verifier_problems(folder: Path) -> list[str]:
    """Every way the package ``folder`` falls short of a deterministic verifier: each module imports
    only ALLOWED_IMPORTS, ``contract`` and its own package, and reaches no builtin that loads or runs
    code, no private attribute and no file-writing method; ``__init__.py`` defines the three functions."""
    problems: list[str] = []
    for module in sorted(folder.rglob("*.py")):
        name = f"verifier/{module.relative_to(folder).as_posix()}"
        if not stat.S_ISREG(module.lstat().st_mode):
            problems.append(f"{name}: is not a regular file")
            continue
        try:
            tree = ast.parse(module.read_text(encoding="utf-8"), filename=str(module))
        except SyntaxError as error:
            problems.append(f"{name}:{error.lineno}: not valid Python")
            continue
        for node in ast.walk(tree):
            line = getattr(node, "lineno", 0)
            modules: list[str] = []
            if isinstance(node, ast.Import):
                modules = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                if node.level == 0:
                    modules = [node.module or ""]
                problems += [f"{name}:{line}: imports {alias.name!r}" for alias in node.names if alias.name.startswith("_") or alias.name in FORBIDDEN_ATTRIBUTES]
            problems += [f"{name}:{line}: imports {module!r}" for module in modules if module.split(".")[0] not in ALLOWED_IMPORTS | {"contract"}]
            if isinstance(node, ast.Name) and node.id in FORBIDDEN_NAMES:
                problems.append(f"{name}:{line}: uses {node.id}()")
            if isinstance(node, ast.Attribute) and (node.attr.startswith("_") or node.attr in FORBIDDEN_ATTRIBUTES):
                problems.append(f"{name}:{line}: uses .{node.attr}")
        if module == folder / "__init__.py":
            functions = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
            for function, count in SIGNATURES.items():
                found = functions.get(function)
                names = None if found is None else tuple(arg.arg for arg in found.args.posonlyargs + found.args.args)
                if names is None or (len(names) != count and not (function == "verify_task" and names in (OLDER_TASK, TRACED_TASK))):
                    problems.append(f"{name}: defines no {function}() of {count} positional arguments")
    return problems


# ---------------------------------------------------------------------------------------------------
# A plugin task's cases, and pinning a case's right answer.


@dataclass
class NoAnswer(Output):
    """The answer of a task whose older contract names no output class: nothing (an empty answer.json); the
    agent's answer is the files it writes, which the task's verifier judges."""


@dataclass
class Refusal:
    """A case to refuse: its input, and text the pinning tool's error holds when it rejects it."""

    arguments: dict[str, Any]
    reference_error: str


@dataclass
class Cases(Output):
    """cases/<plugin>.json: the task the plugin is benchmarked by and its inputs, to answer and to
    refuse, or the bug that leaves it none; with the plugin version make_cases.py checked them at."""

    plugin: str
    task: str
    # null for a bug entered before versions were kept.
    version: str | None
    # Why the task has no case, or null; a task with a bug is never tried again.
    bug: str | None
    # What a coding agent is told that the task's input does not say: its universe and data source; null with a bug.
    context: str | None
    answer: list[dict[str, Any]]
    refuse: list[Refusal]

    def ids(self) -> list[str]:
        """Its cases: <plugin>-<n>, the inputs to answer first."""
        return [f"{self.plugin}-{index:02d}" for index in range(1, len(self.answer) + len(self.refuse) + 1)]

    def case(self, id: str) -> tuple[dict[str, Any], Refusal | None]:
        inputs = [(arguments, None) for arguments in self.answer] + [(refusal.arguments, refusal) for refusal in self.refuse]
        return inputs[self.ids().index(id)]


def reference_tool(task: TaskDefinition) -> str | None:
    """The tool that pins the task's right answer: its reference tool; for a tool task without one,
    its one tool; None for an agent task without one, whose verifier judges with reference None."""
    if task.reference is not None:
        return task.reference
    if task.runner == "tool":
        [tool] = task.tools
        return tool
    if task.runner == "agent":
        return None
    raise ValueError(f"task {task.id!r}: the benchmark cannot pin a {task.runner} task without a reference tool")


# The files a case's workspace starts with (its inputs, such as a seeded log a generator wrote), by relative
# path: set while a case is made, and written into every workspace made for it (seeded).
CASE_FILES: contextvars.ContextVar[dict[str, bytes]] = contextvars.ContextVar("CASE_FILES", default={})
# Their modification times, by relative path (a task whose rules read a file's mtime).
CASE_TIMES: contextvars.ContextVar[dict[str, float]] = contextvars.ContextVar("CASE_TIMES", default={})
# The case's prepared environment: the workspace folder of a uv project (pyproject.toml and uv.lock) among its
# inputs, or None. Every workspace made for the case builds its .venv there, offline, from ENV_CACHE; so does
# every run (use-cases/files/NNN.env.json names it), after install.sh has fetched its packages into ENV_CACHE.
CASE_ENV: contextvars.ContextVar[str | None] = contextvars.ContextVar("CASE_ENV", default=None)
# The reference tool whose own written tree is the case's inputs (it makes its tree and never makes it over):
# it runs in a fresh workspace, as when the tree was made.
INPUTS_BY: contextvars.ContextVar[str | None] = contextvars.ContextVar("INPUTS_BY", default=None)
# What install.sh fetches and runs share, apart from outputs/ (which holds only run folders): the cases'
# Python packages (.cache/uv-env) and the upload slots (.cache/upload-slots).
CACHE = ROOT / ".cache"
ENV_CACHE = CACHE / "uv-env"


def env_sync(project: Path, offline: bool, timeout: float = 1800) -> None:
    """The uv project at ``project`` synced into project/.venv (its lock as it is, no download of Python),
    from ENV_CACHE: online to fill the cache, or offline from it, as every run does."""
    command = ["uv", "sync", "--frozen", "--quiet", *(["--offline"] if offline else [])]
    env = {**{key: value for key, value in os.environ.items() if key in ("PATH", "HOME")}, "UV_CACHE_DIR": str(ENV_CACHE), "UV_PYTHON_DOWNLOADS": "never"}
    completed = subprocess.run(command, cwd=project, env=env, capture_output=True, text=True, timeout=timeout)
    if completed.returncode:
        raise RuntimeError(f"the case's environment at {project.name} could not be {'built offline' if offline else 'fetched'}: {(completed.stderr or completed.stdout).strip()[-1000:]}")


def seeded(workspace: Path) -> Path:
    """``workspace`` holding the case's inputs (CASE_FILES), each with its modification time (CASE_TIMES), and
    the case's prepared environment built (CASE_ENV)."""
    times = CASE_TIMES.get()
    for name, content in CASE_FILES.get().items():
        (workspace / name).parent.mkdir(parents=True, exist_ok=True)
        (workspace / name).write_bytes(content)
        if name in times:
            os.utime(workspace / name, (times[name], times[name]))
    if CASE_ENV.get() is not None:
        env_sync(workspace / CASE_ENV.get(), offline=True)
    return workspace


async def pin(manifest: PluginManifest, tool: str | None, arguments: dict[str, Any], refusal: Refusal | None, timeout: float) -> tuple[dict[str, Any] | None, str | None]:
    """``tool``'s answer to a case to answer, or its rejection of a case to refuse, which must hold the
    text the cases file names; (None, None) for a task with no tool to pin it."""
    if tool is None:
        return None, None
    with tempfile.TemporaryDirectory() as scratch:
        try:
            workspace = Path(scratch) if tool == INPUTS_BY.get() else seeded(Path(scratch))
            output = await call_tool(manifest, tool, arguments, workspace=workspace, timeout=timeout)
        except (RuntimeError, ValueError) as error:
            if refusal is None:
                raise RuntimeError(f"{tool} could not answer {json.dumps(arguments)}, a case to answer: {error}") from error
            if refusal.reference_error not in str(error):
                raise RuntimeError(f"{tool} rejected {json.dumps(arguments)} without {refusal.reference_error!r}: {error}") from error
            return None, str(error)
    if refusal is not None:
        raise RuntimeError(f"{tool} answered {json.dumps(arguments)}, a case to refuse")
    return output, None


def read_answer(workspace: Path) -> tuple[dict[str, Any] | None, str | None, str | None]:
    """The output, refusal or failure a coding agent's answer.json gives: one strict UTF-8 JSON object
    (no duplicate keys, no NaN or Infinity), or {"refused": "<why>"}."""
    try:
        fd = os.open(workspace / "answer.json", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return None, None, "wrote no answer.json"
    except OSError as error:
        return None, None, f"cannot open answer.json: {error.strerror}"
    if not stat.S_ISREG(os.fstat(fd).st_mode):
        os.close(fd)
        return None, None, "answer.json is not a regular file"
    with os.fdopen(fd, "rb") as answer:
        data = answer.read(ANSWER_MAX_BYTES + 1)

    def pairs(items: list[tuple[str, Any]]) -> dict[str, Any]:
        if len({key for key, _ in items}) != len(items):
            raise ValueError("duplicate key")
        return dict(items)

    def finite(text: str) -> float:
        if not math.isfinite(value := float(text)):
            raise ValueError(f"non-finite number {text}")
        return value

    def constant(name: str) -> Any:
        raise ValueError(f"non-finite number {name}")

    try:
        if len(data) > ANSWER_MAX_BYTES:
            raise ValueError(f"over the {ANSWER_MAX_BYTES} byte limit")
        value = json.loads(data.decode("utf-8"), object_pairs_hook=pairs, parse_constant=constant, parse_float=finite)
        if not isinstance(value, dict):
            raise ValueError(f"top level is {type(value).__name__}, not an object")
        json.dumps(value, ensure_ascii=False).encode("utf-8")
    except (ValueError, RecursionError) as error:
        return None, None, f"answer.json is invalid: {error}"
    if set(value) == {"refused"}:
        reason = value["refused"]
        if not isinstance(reason, str) or not reason.strip():
            return None, None, "answer.json needs a nonempty refusal reason"
        return None, reason, None
    return value, None, None


# ---------------------------------------------------------------------------------------------------
# The sandbox every plugin process runs in, and its one way out.

# What a seatbelt sandbox reads: the system's programs, libraries, certificates and installed software.
MACOS_SYSTEM = ("/usr", "/bin", "/sbin", "/System", "/Library", "/private/etc", "/private/var/db/timezone", "/dev", "/opt/homebrew")
# The kernel facts a program asks about itself and its machine; not other processes' arguments.
MACOS_SYSCTLS = (
    "kern.version", "kern.hostname", "kern.argmax", "kern.maxfilesperproc", "kern.maxproc", "kern.ngroups",
    "kern.secure_kernel", "kern.usrstack64", "kern.boottime", "sysctl.proc_cputype", "sysctl.proc_translated", "vm.loadavg",
)
# The system services TLS and name lookups need.
MACOS_SERVICES = ("com.apple.system.opendirectoryd.libinfo", "com.apple.trustd", "com.apple.trustd.agent", "com.apple.SystemConfiguration.configd")
# The Python plugins run on (the real installation behind this venv's interpreter), set by isolate().
_python: Path | None = None


def isolate() -> None:
    """Ready the sandbox plugin processes run in: macOS's seatbelt, on the Python behind this one."""
    global _python
    if sys.platform != "darwin" or shutil.which("sandbox-exec") is None:
        raise RuntimeError("the benchmark's sandbox is macOS's sandbox-exec, which this machine does not have")
    _python = Path(sys._base_executable).resolve()


def quoted(path: Path | str) -> str:
    return '"' + str(path).replace("\\", "\\\\").replace('"', '\\"') + '"'


def _public_address(host: str) -> tuple[str, int] | None:
    """The first address of ``host``:443 when every one of its addresses is public, else None."""
    try:
        addresses = [info[4] for info in socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)]
    except OSError:
        return None
    if not addresses or not all(ipaddress.ip_address(address[0]).is_global for address in addresses):
        return None
    return addresses[0][0], addresses[0][1]


def _relay(one: socket.socket, other: socket.socket) -> None:
    """Copy bytes both ways until either side closes or both stay idle for five minutes."""
    while True:
        ready, _, _ = select.select([one, other], [], [], 300.0)
        if not ready:
            return
        for source in ready:
            data = source.recv(65536)
            if not data:
                return
            (other if source is one else one).sendall(data)


class _Proxy(socketserver.ThreadingMixIn, socketserver.TCPServer):
    daemon_threads = True


@contextmanager
def egress(hosts: Sequence[str]) -> Iterator[int]:
    """While the block runs, a loopback HTTPS proxy answering ``CONNECT host:443`` for ``hosts`` only
    (no other port, no plain HTTP, no host with a private address); its port."""
    allowed = frozenset(host.lower() for host in hosts)

    class Handler(socketserver.BaseRequestHandler):
        def handle(self) -> None:
            client: socket.socket = self.request
            head = b""
            while b"\r\n\r\n" not in head:
                chunk = client.recv(1024)
                if not chunk or len(head) + len(chunk) > 8192:
                    return
                head += chunk
            method, _, rest = head.split(b"\r\n", 1)[0].decode("latin-1").partition(" ")
            host, _, port = rest.partition(" ")[0].rpartition(":")
            address = _public_address(host) if method == "CONNECT" and port == "443" and host.lower() in allowed else None
            if address is None:
                client.sendall(b"HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\n\r\n")
                return
            try:
                upstream = socket.create_connection(address, timeout=10.0)
            except OSError:
                client.sendall(b"HTTP/1.1 502 Bad Gateway\r\nContent-Length: 0\r\n\r\n")
                return
            with upstream:
                upstream.settimeout(None)
                client.sendall(b"HTTP/1.1 200 Connection established\r\n\r\n")
                _relay(client, upstream)

    server = _Proxy(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield server.server_address[1]
    finally:
        server.shutdown()
        server.server_close()


@contextmanager
def launch(argv: Sequence[str], *, root: Path, env: dict[str, str], readable: Sequence[Path] = (), writable: Sequence[Path] = (), hosts: Sequence[str] = ()) -> Iterator[tuple[list[str], dict[str, str]]]:
    """The command and environment that run ``argv`` in the sandbox for the plugin at ``root``, while
    the block runs: it sees ``env`` beyond the basics, reads ``readable`` and the plugin's folder,
    writes ``writable`` and reaches ``hosts``."""
    if _python is None:
        raise RuntimeError("the sandbox is not ready: isolate() was not called")
    root = root.resolve()
    readable, writable = [path.resolve() for path in readable], [path.resolve() for path in writable]
    with egress(hosts) as port, tempfile.TemporaryDirectory(prefix="taskbench-sandbox-") as folder:
        home = Path(folder).resolve()
        # uv, the git it builds a git source (slimconfig) with, and the Python plugins run on. Only the
        # binaries and git's exec path are readable: never a parent folder, which can be the home.
        git = shutil.which("git")
        binaries = [Path(found).resolve() for found in [shutil.which("uv"), git] if found]
        git_exec = [Path(subprocess.run([git, "--exec-path"], capture_output=True, text=True, check=True).stdout.strip())] if git else []
        runtime = sorted({Path(sys.base_prefix), Path(sys.prefix), _python.parent.parent, *([Path(os.environ["UV_PYTHON_INSTALL_DIR"])] if os.environ.get("UV_PYTHON_INSTALL_DIR") else [])})
        reads = [*MACOS_SYSTEM, *runtime, _python.parent, *git_exec, root, *readable, *writable, home]
        profile = "\n".join(
            [
                "(version 1)",
                "(deny default)",
                "(allow process-exec process-fork)",
                "(allow signal (target same-sandbox))",
                # Explicitly: under `deny default` alone, another process's arguments and environment still read.
                "(deny process-info*)",
                "(allow process-info* (target self))",
                "(allow file-read-metadata)",
                '(allow file-read* (literal "/") '
                + " ".join([*(f"(subpath {quoted(path)})" for path in reads), *(f"(literal {quoted(path)})" for path in binaries)])
                + ")",
                '(allow file-write* (literal "/dev/null") ' + " ".join(f"(subpath {quoted(path)})" for path in [*writable, home]) + ")",
                '(allow sysctl-read (sysctl-name-prefix "hw.") (sysctl-name-prefix "machdep.") (sysctl-name-prefix "kern.os") '
                + " ".join(f'(sysctl-name "{name}")' for name in MACOS_SYSCTLS)
                + ")",
                "(allow mach-lookup " + " ".join(f'(global-name "{name}")' for name in MACOS_SERVICES) + ")",
                f'(allow network-outbound (remote tcp "localhost:{port}"))',
            ]
        )
        proxy = f"http://127.0.0.1:{port}"
        inside = {
            "PATH": ":".join([*(str(binary.parent) for binary in binaries), str(_python.parent), "/usr/bin", "/bin"]),
            "HOME": str(home),
            "TMPDIR": str(home),
            "HTTPS_PROXY": proxy,
            "https_proxy": proxy,
            "HTTP_PROXY": proxy,
            "http_proxy": proxy,
            "UV_CACHE_DIR": str(home / "uv-cache"),
            "UV_LINK_MODE": "copy",
            "UV_PYTHON_DOWNLOADS": "never",
            **({"UV_PYTHON_INSTALL_DIR": os.environ["UV_PYTHON_INSTALL_DIR"]} if os.environ.get("UV_PYTHON_INSTALL_DIR") else {}),
            **env,
        }
        # In `root`, through sh: macOS's env has -C only since macOS 15.
        yield ["/usr/bin/sandbox-exec", "-p", profile, "/bin/sh", "-c", 'cd -- "$0" && exec "$@"', str(root), *argv], inside


@contextmanager
def prepared_plugin(plugin: str, timeout: float) -> Iterator[Path]:
    """The plugin's source folder copied out of the checkout (so uv cannot find the benchmark's project),
    its Python environment readied in the sandbox, while the block runs."""
    source = SUBMISSIONS / plugin
    if not source.is_dir():
        raise FileNotFoundError(f"no submission {plugin} in {SUBMISSIONS}")
    with tempfile.TemporaryDirectory(prefix="taskbench-plugin-") as directory:
        root = Path(directory).resolve() / plugin
        shutil.copytree(source, root, symlinks=True)
        sync = [*SYNC, "--python", str(_python), "--quiet"]
        with launch(sync, root=root, env={}, writable=[root], hosts=INSTALL_HOSTS) as (argv, env):
            subprocess.run(argv, cwd=root, env=env, check=True, timeout=timeout)
        # Its uv.lock must match its pyproject.toml: checked here, where a git source can be reached.
        with launch(["uv", "lock", "--check", "--quiet"], root=root, env={}, writable=[root], hosts=INSTALL_HOSTS) as (argv, env):
            completed = subprocess.run(argv, cwd=root, env=env, capture_output=True, text=True, timeout=timeout)
        if completed.returncode:
            # A lock stale only in the plugin's own version entry is relocked in this copy, never in the submission.
            before = (root / "uv.lock").read_text(encoding="utf-8").splitlines()
            with launch(["uv", "lock", "--quiet"], root=root, env={}, writable=[root], hosts=INSTALL_HOSTS) as (argv, env):
                relocked = subprocess.run(argv, cwd=root, env=env, capture_output=True, text=True, timeout=timeout)
            after = (root / "uv.lock").read_text(encoding="utf-8").splitlines()
            name = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"]["name"]
            changed = [index for index, (old, new) in enumerate(zip(before, after)) if old != new]
            if relocked.returncode or len(before) != len(after) or not changed or any(
                not before[index].startswith("version = ") or before[index - 1] != f'name = "{name}"' for index in changed
            ):
                raise RuntimeError(f"{plugin}: `uv lock --check` failed: {(completed.stderr or completed.stdout).strip() or f'exit {completed.returncode}'}")
            print(f"{plugin}: uv.lock was stale only in {name}'s own version; relocked in the copy made for this run", flush=True)
        yield root


# ---------------------------------------------------------------------------------------------------
# A plugin's tools: its MCP server, in the sandbox, every input and output checked.


def check_input(manifest: PluginManifest, tool: str, arguments: dict[str, Any]) -> None:
    try:
        build_output(arguments, manifest.tool(tool).input_type)
    except ValueError as error:
        raise ValueError(f"invalid input for {tool}: {error}") from error
    # The host's older verify_input(tool, inputs) takes the input as plain JSON, not as its contract class.
    older = _second_argument(manifest.root / "verifier", "verify_input") == "inputs"
    verdict = verify(manifest, "verify_input", [tool, arguments], [None, None if older else manifest.tool(tool).input_class], None)
    if not verdict["valid"]:
        raise ValueError(f"plugin input verification failed: {verdict['message']}")


def _strings(value: Any) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _strings(item)


async def call_tool(
    manifest: PluginManifest, tool: str, arguments: dict[str, Any], *, workspace: Path, timeout: float, trace: tuple[Path, Sequence[str]] | None = None
) -> dict[str, Any]:
    """_call_tool, with an error group from the plugin's session (its server failing under the MCP client's
    task group) raised as one RuntimeError naming every error in it."""
    try:
        return await _call_tool(manifest, tool, arguments, workspace=workspace, timeout=timeout, trace=trace)
    except ExceptionGroup as group:
        leaves = [error for error in _leaves(group)]
        raise RuntimeError(f"{manifest.id} {tool} failed: " + "; ".join(f"{type(error).__name__}: {error}" for error in leaves)) from group


def _leaves(group: BaseExceptionGroup) -> Iterator[BaseException]:
    """The errors an exception group holds, nested groups opened."""
    for error in group.exceptions:
        yield from _leaves(error) if isinstance(error, BaseExceptionGroup) else [error]


async def _call_tool(
    manifest: PluginManifest, tool: str, arguments: dict[str, Any], *, workspace: Path, timeout: float, trace: tuple[Path, Sequence[str]] | None = None
) -> dict[str, Any]:
    """Run one plugin tool, which writes only inside ``workspace``; its checked output. ``timeout``
    bounds the launch and the call separately. With ``trace`` (a file, and the task's data tools), the
    server runs with tracer/sitecustomize.py, which records into the file what the call reads."""
    # Bad input is refused before the plugin is launched.
    check_input(manifest, tool, arguments)
    return (await _session_calls(manifest, [{"tool": tool, "arguments": arguments}], workspace=workspace, timeout=timeout, trace=trace))[0]


async def served_tools(manifest: PluginManifest, *, workspace: Path, timeout: float) -> set[str]:
    """The tools the plugin's server serves exactly as its manifest declares them."""
    async with AsyncExitStack() as stack:
        argv, launch_env = stack.enter_context(
            launch(manifest.command, root=manifest.root, env={WORKSPACE_ENV: str(workspace.resolve()), "UV_NO_SYNC": "1", "UV_OFFLINE": "1"}, writable=[workspace], hosts=manifest.hosts)
        )
        params = StdioServerParameters(command=argv[0], args=argv[1:], cwd=manifest.root, env=launch_env)
        read, write = await stack.enter_async_context(stdio_client(params))
        session = await stack.enter_async_context(ClientSession(read, write))
        with anyio.fail_after(timeout):
            await session.initialize()
            offered = {item.name: item for item in (await session.list_tools()).tools}
    return {tool.name for tool in manifest.tools if tool.name in offered and same_schema(offered[tool.name].inputSchema, tool.input) and served_output(offered[tool.name].outputSchema, tool.output)}


def _shape_of(schema: Any) -> Any:
    """A JSON Schema without what does not change what it accepts: titles, descriptions, examples, defaults;
    with its required names in order."""
    if isinstance(schema, dict):
        return {key: sorted(value) if key == "required" else _shape_of(value) for key, value in schema.items() if key not in ("title", "description", "examples", "default") and not (key == "required" and value == [])}
    if isinstance(schema, list):
        return [_shape_of(entry) for entry in schema]
    return schema


def served_output(served: Any, declared: Any) -> bool:
    """Whether a served tool's output schema fits the manifest's: the same, or none declared by the server
    (an older server listing its tools by hand); every output is checked against the declared type anyway."""
    return served is None or same_schema(served, declared)


def same_schema(served: Any, declared: Any) -> bool:
    """Whether a served tool's schema accepts what the manifest's declares: equal once titles, descriptions,
    examples and defaults are set aside."""
    return _shape_of(served) == _shape_of(declared)


async def call_tools(
    manifest: PluginManifest, calls: list[dict[str, Any]], *, workspace: Path, timeout: float, resolve: Any = None,
    trace: tuple[Path, Sequence[str]] | None = None, after: Any = None,
) -> list[dict[str, Any]]:
    """Several plugin tool calls made in order in ONE session of its server (state a call leaves in the
    server, such as a run a set-up call starts, is there for the next); each output checked as call_tool
    checks one. ``resolve(arguments, outputs)`` gives each call's arguments from the earlier outputs, and
    ``after(call, arguments)`` is called after each (with ``trace``, to split what each call read)."""
    try:
        return await _session_calls(manifest, calls, workspace=workspace, timeout=timeout, resolve=resolve, trace=trace, after=after)
    except ExceptionGroup as group:
        raise RuntimeError(f"{manifest.id} failed: " + "; ".join(f"{type(error).__name__}: {error}" for error in _leaves(group))) from group


async def _session_calls(
    manifest: PluginManifest, calls: list[dict[str, Any]], *, workspace: Path, timeout: float, trace: tuple[Path, Sequence[str]] | None = None, resolve: Any = None,
    after: Any = None,
) -> list[dict[str, Any]]:
    """The calls made in order in one session of the plugin's server, each output checked."""
    env = {**{name: os.environ[name] for name in manifest.env if name in os.environ}, WORKSPACE_ENV: str(workspace.resolve())}
    missing = [name for name in manifest.env if not env.get(name)]
    if missing:
        raise RuntimeError(f"{manifest.id}: this environment cannot run the plugin: {', '.join(missing)} not set (declared in .env)")
    readable, writable = [], [workspace]
    if trace is not None:
        readable, writable = [TRACER], [workspace, trace[0].parent]
        env |= {"PYTHONPATH": str(TRACER), "TASKBENCH_TRACE": str(trace[0]), "TASKBENCH_TRACE_TOOLS": ",".join(trace[1]), "TASKBENCH_TRACE_WORKSPACE": str(workspace)}
    outputs: list[dict[str, Any]] = []
    async with AsyncExitStack() as stack:
        # Its environment was built when it was readied: its runs neither sync it nor reach the package index.
        argv, launch_env = stack.enter_context(
            launch(manifest.command, root=manifest.root, env={**env, "UV_NO_SYNC": "1", "UV_OFFLINE": "1"}, readable=readable, writable=writable, hosts=manifest.hosts)
        )
        params = StdioServerParameters(command=argv[0], args=argv[1:], cwd=manifest.root, env=launch_env)
        read, write = await stack.enter_async_context(stdio_client(params))
        session = await stack.enter_async_context(ClientSession(read, write))
        with anyio.fail_after(timeout):
            await session.initialize()
            offered = {item.name: item for item in (await session.list_tools()).tools}
        for call in calls:
            tool = call["tool"]
            arguments = call["arguments"] if resolve is None else resolve(call["arguments"], outputs)
            check_input(manifest, tool, arguments)
            # The tool called must be served exactly as the manifest declares it; a declared tool the server lacks
            # fails only when it is called.
            definition = manifest.tool(tool)
            served = offered.get(definition.name)
            if served is None or not same_schema(served.inputSchema, definition.input) or not served_output(served.outputSchema, definition.output):
                raise RuntimeError(f"{manifest.id} MCP server does not offer {definition.name!r} as its manifest declares it")
            with anyio.fail_after(timeout):
                result = await session.call_tool(tool, arguments=arguments)
            outputs.append(await _checked(manifest, tool, arguments, result, workspace))
            if after is not None:
                after(call, arguments)
    return outputs


async def _checked(manifest: PluginManifest, tool: str, arguments: dict[str, Any], result: Any, workspace: Path) -> dict[str, Any]:
    """One call's result as its output, checked: one structured or JSON result of the declared type, naming
    no workspace folder, and accepted by the plugin's verify_output."""
    text = [item.text for item in result.content if isinstance(item, TextContent)]
    if result.isError:
        raise RuntimeError(f"{manifest.id} {tool} failed: {' '.join(text) or 'no message'}")
    if result.structuredContent is not None:
        response = result.structuredContent
    elif len(text) == 1:
        response = json.loads(text[0])
    else:
        raise RuntimeError(f"{manifest.id} must return exactly one MCP text result")
    definition = manifest.tool(tool)
    try:
        build_output(response, definition.output_type)
    except ValueError as error:
        raise RuntimeError(f"invalid output from {tool}: {error}") from error
    roots = {str(workspace), str(workspace.resolve())}
    if any(root in text for text in _strings(response) for root in roots):
        raise RuntimeError(f"invalid output from {tool}: it names the run's workspace folder, which is gone once the run ends")
    # The host's older value checks (verify_input(tool, inputs)) take plain JSON, in verify_output too.
    older = _second_argument(manifest.root / "verifier", "verify_input") == "inputs"
    classes = [None, None, None, None] if older else [None, definition.input_class, definition.output_class, None]
    verdict = await anyio.to_thread.run_sync(verify, manifest, "verify_output", [tool, arguments, response, str(workspace.resolve())], classes, workspace)
    if not verdict["valid"]:
        raise RuntimeError(f"plugin output verification failed: {verdict['message']}")
    return response


# ---------------------------------------------------------------------------------------------------
# The verifier: one function call, in a fresh sandboxed process, twice.

# Run with this Python as `python -I -c VERIFIER`. stdin is {"verifier", "contract", "function",
# "arguments", "classes", "modules"}; stdout is the function's JSON result. It imports only the
# standard library and slimconfig.
VERIFIER = r'''
import contextlib, dataclasses, enum, importlib, importlib.util, json, os, socket, subprocess, sys
from slimconfig import Output, build_output, plain_output

sys.dont_write_bytecode = True
request = json.load(sys.stdin)
for module in request["modules"]:
    importlib.import_module(module)


def load(name, path, **options):
    spec = importlib.util.spec_from_file_location(name, path, **options)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    return spec, module


spec, contract = load("contract", request["contract"])
spec.loader.exec_module(contract)


def disabled(*args, **kwargs):
    raise PermissionError("plugin verifiers may not use the network or launch processes")


for owner, names in (
    (socket, ("socket", "create_connection", "getaddrinfo", "socketpair")),
    (subprocess, ("Popen", "run", "call", "check_call", "check_output")),
    (os, ("system", "popen", "fork", "execv", "execve", "execvp", "spawnv", "posix_spawn")),
):
    for name in names:
        if hasattr(owner, name):
            setattr(owner, name, disabled)


class NoNewImports:
    """Refuse every module not already loaded, except the verifier's own."""

    def find_spec(self, name, path=None, target=None):
        if name.startswith("plugin_verifier."):
            return None
        raise ImportError(f"plugin verifiers may not import {name!r}")


folder = request["verifier"]
spec, module = load("plugin_verifier", os.path.join(folder, "__init__.py"), submodule_search_locations=[folder])
sys.meta_path.insert(0, NoNewImports())


def build(value, name):
    if name is None or value is None:
        return value
    if isinstance(name, dict):
        return {key: build(item, name.get(key)) for key, item in value.items()}
    return build_output(value, getattr(contract, name))


def as_json(value):
    if isinstance(value, Output) and dataclasses.is_dataclass(value):
        return plain_output(value)
    if isinstance(value, enum.Enum):
        return value.value
    raise TypeError(f"a verifier result holds {type(value).__name__}, which is not JSON")


with contextlib.redirect_stdout(sys.stderr):
    spec.loader.exec_module(module)
    function = getattr(module, request["function"])
    typed = lambda: [build(value, name) for value, name in zip(request["arguments"], request["classes"], strict=True)]
    first, second = function(*typed()), function(*typed())
first = json.dumps(first, sort_keys=True, default=as_json)
if first != json.dumps(second, sort_keys=True, default=as_json):
    raise RuntimeError(f"{request['function']}() is not deterministic: two calls disagreed")
sys.stdout.write(first)
'''


def verify(manifest: PluginManifest, function: str, arguments: list[Any], classes: list[Any], workspace: Path | None) -> dict[str, Any]:
    """The plugin's verifier ``function`` on ``arguments``, each built into its contract class first:
    its result, ``valid``, ``score``, ``message`` and ``details``. It may read ``workspace`` and write nothing."""
    root = manifest.root
    problems = verifier_problems(root / "verifier")
    if problems:
        raise ValueError(f"{root / 'verifier'} is not a deterministic verifier: " + "; ".join(problems))
    request = {
        "verifier": str(root / "verifier"),
        "contract": str(root / CONTRACT),
        "function": function,
        "arguments": arguments,
        "classes": classes,
        "modules": sorted(ALLOWED_IMPORTS),
    }
    with launch([sys.executable, "-I", "-c", VERIFIER], root=root, env={}, readable=[] if workspace is None else [workspace]) as (argv, env):
        completed = subprocess.run(argv, input=json.dumps(request), capture_output=True, text=True, timeout=VERIFIER_TIMEOUT, cwd=root, env=env)
    if completed.returncode:
        reason = completed.stderr.strip().splitlines()[-1:] or [f"exit {completed.returncode}"]
        raise RuntimeError(f"verifier {function}() failed: {reason[0]}")
    result = json.loads(completed.stdout)
    if (result is None or isinstance(result, str)) and function == "verify_task":
        # An older verifier's verdict: None or PASS when valid; else the problem as text (FAIL and its errors).
        result = {"valid": result is None or result.strip() == "PASS", "message": "valid" if result is None else result.strip()}
    elif function in ("verify_input", "verify_output") and (result is None or isinstance(result, str)):
        # The host's older value checks: None when the value is valid, else the problem as text.
        result = {"valid": result is None, "message": "valid" if result is None else result}
    if not isinstance(result, dict) or not isinstance(result.get("valid"), bool) or not isinstance(result.get("message"), str):
        raise TypeError(f"{function}() must return a mapping with a bool valid and a str message")
    return result


def verify_task(manifest: PluginManifest, task: str, arguments: dict[str, Any], output: dict[str, Any], reference: dict[str, Any] | None, workspace: Path) -> dict[str, Any]:
    """The plugin's verdict on ``output`` for the task's ``arguments``, against its pinned ``reference``."""
    definition = manifest.task(task)
    pinned = None if definition.reference is None else manifest.tool(definition.reference).output_class
    interface = task_interface(manifest.root / "verifier")
    if interface == "older":
        # It judges the agent's files in the workspace; the output is not one of its arguments.
        return verify(manifest, "verify_task", [task, arguments, reference, str(workspace.resolve())], [None, definition.input_class, pinned, None], workspace)
    if interface == "tools":
        context = {"workspace": str(workspace.resolve()), "reference": reference}
        return verify(manifest, "verify_task", [task, list(definition.tools), arguments, output, context], [None, None, None, None, None], workspace)
    if interface == "traced":
        # It reads the agent's own action trace file from the workspace; the argument trace is empty.
        return verify(manifest, "verify_task", [task, arguments, reference, str(workspace.resolve()), []], [None, definition.input_class, pinned, None, None], workspace)
    return verify(
        manifest,
        "verify_task",
        [task, arguments, output, reference, str(workspace.resolve())],
        [None, definition.input_class, definition.output_class, pinned, None],
        workspace,
    )



# ---------------------------------------------------------------------------------------------------
# Where a skill says to write the answer: the folder the agent started in, never its skill's folder, which is
# the only other folder a harness names. benchmark/answer_location.py puts it in every existing SKILL.md.
ANSWER_LOCATION = "Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder"

# The skill a coding agent is given: plain instructions, with only the answer's shape formatted, by placeholders.
SKILL = """\
---
{frontmatter}---

# {title}

{body}

## Your answer

""" + ANSWER_LOCATION + """: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{shape}
```

Its fields:

{fields}
{order}{decline}"""
# How a skill says to decline, for a task with a case to decline; the body says when.
DECLINE = """
If the case cannot be done, by the rules above, write `{"refused": "<why>"}` to `answer.json` instead.
"""


def _text(value: Any) -> str:
    return value if isinstance(value, str) else json.dumps(value)


def _plain(description: str) -> str:
    """A field's description without its examples (", such as ..." and what follows a colon)."""
    return re.split(r",? such as |: ", description, maxsplit=1)[0].strip().rstrip(".,")


# A placeholder written without quotes (a number's, a boolean's, a nullable value's) is wrapped in UNQUOTED until
# the shape is written out as JSON (unquoted), which drops the wrapping and its quotes.
UNQUOTED = "\x00"
# The type a placeholder written without quotes names.
PLACEHOLDER_KINDS = {"integer": "a whole number", "number": "a number", "boolean": "true or false"}


def unquoted(text: str) -> str:
    """The JSON text of a shape, its UNQUOTED placeholders written without quotes."""
    return re.sub(r'"\\u0000(.*?)\\u0000"', r"\1", text)


def placeholder(kind: str | None, what: str, nullable: bool) -> str:
    """A value's placeholder: "<what it is>" for text; for a number, a boolean or a nullable value its type
    first and no quotes, such as <a whole number: usable addresses> or <a number or null: the score>."""
    hint = PLACEHOLDER_KINDS.get(kind)
    if hint is None and not nullable:
        return f"<{what}>"
    hint = f"{hint or 'text'} or null" if nullable else hint
    return f"{UNQUOTED}<{hint}: {what}>{UNQUOTED}"


def _shape(schema: dict[str, Any]) -> Any:
    """The JSON Schema's shape, every value a placeholder (see placeholder()), never an example value."""
    if "anyOf" in schema:
        option = next(option for option in schema["anyOf"] if option.get("type") != "null") | {"description": schema.get("description", "")}
        nullable = any(option.get("type") == "null" for option in schema["anyOf"])
        if nullable and option.get("type") not in ("object", "array") and "enum" not in option:
            what = _plain(option.get("description", ""))
            return placeholder(option.get("type"), what[:1].lower() + what[1:] if what else option.get("type", "value"), True)
        return _shape(option)
    kind = schema.get("type")
    if kind == "object":
        if not schema.get("properties") and isinstance(schema.get("additionalProperties"), dict):
            return {"<key>": _shape(schema["additionalProperties"])}
        return {name: _shape(entry) for name, entry in schema.get("properties", {}).items()}
    if kind == "array":
        return [_shape(schema["items"] | {"description": schema["items"].get("description", "")})]
    if "enum" in schema:
        return "<one of " + ", ".join(_text(value) for value in schema["enum"]) + ">"
    what = _plain(schema.get("description", ""))
    return placeholder(kind, what[:1].lower() + what[1:] if what else kind, False)


def _fields(schema: dict[str, Any], depth: int = 0) -> list[str]:
    """The object schema's fields as a nested list: name, kind and description, without examples."""
    lines = []
    for name, entry in schema["properties"].items():
        nullable = "anyOf" in entry and any(option.get("type") == "null" for option in entry["anyOf"])
        if "anyOf" in entry:
            entry = next(option for option in entry["anyOf"] if option.get("type") != "null") | {"description": entry.get("description", "")}
        kind = {"string": "text", "integer": "whole number", "number": "number", "boolean": "true or false", "object": "object", "array": "list"}[entry.get("type", "string")]
        if "enum" in entry:
            kind = "one of " + ", ".join(f"`{_text(value)}`" for value in entry["enum"])
        kind += " or null" if nullable else ""
        optional = "" if name in schema.get("required", []) else ", optional"
        description = _plain(entry.get("description", ""))
        lines.append(f"{'  ' * depth}- `{name}` ({kind}{optional})" + (f": {description}" if description else ""))
        item = entry["items"] if entry.get("type") == "array" else entry
        if item.get("type") == "object" and item.get("properties"):
            lines += _fields(item, depth + 1)
        elif item.get("type") == "object" and isinstance(item.get("additionalProperties"), dict):
            value = item["additionalProperties"]
            kinds = {"string": "text", "integer": "whole number", "number": "number", "boolean": "true or false", "object": "object", "array": "list"}
            lines.append(f"{'  ' * (depth + 1)}- each key maps to a {kinds.get(value.get('type', 'string'), 'value')}" + (f": {_plain(value['description'])}" if value.get("description") else ""))
    return lines


def check_description(task: TaskDefinition, description: str) -> str:
    """The skill's description, which must be one line of plain words saying what it does and when to use it,
    from 30 to 200 characters, with no run of four words said twice and no markdown heading."""
    words = re.findall(r"[\w']+", description.lower())
    runs = [tuple(words[i:i + 4]) for i in range(len(words) - 3)]
    problems = [f"it is {len(description)} characters, over 200"] if len(description) > 200 else []
    problems += ["it is not one line"] if "\n" in description or not description.strip() else []
    problems += [f"it is {len(description)} characters, under 30: say what the skill does and when to use it"] if len(description.strip()) < 30 else []
    problems += ["it is a markdown heading, not a sentence"] if description.lstrip().startswith("#") else []
    problems += ["it repeats a run of four words"] if len(runs) != len(set(runs)) else []
    if problems:
        raise ValueError(f"{task.id}: the skill's description {description!r} is rejected: {'; '.join(problems)}")
    return description


def order_rule(name: str, key: str | None) -> str:
    """The sentence fixing the order of the answer's list ``name``: by the text of its entries' ``key``, or
    by its own values (numbers smallest first, text A to Z)."""
    if key is not None:
        return f"List `{name}` sorted by `{key}`, A to Z (plain character order, as Python's sorted() gives)."
    return f"List `{name}` sorted from smallest to largest (numbers by value, text A to Z in plain character order)."


def unnamed(schema: Any, names: Sequence[str]) -> Any:
    """The JSON Schema without each description that names one of ``names`` (the plugin's own files and
    tools, which a skill never names); the skill's body describes those fields instead."""
    if isinstance(schema, list):
        return [unnamed(entry, names) for entry in schema]
    if not isinstance(schema, dict):
        return schema
    return {
        key: unnamed(value, names) for key, value in schema.items()
        if not (key == "description" and isinstance(value, str) and any(re.search(rf"(?<![\w.]){re.escape(name)}(?![\w])", value) for name in names))
    }


def skill_frontmatter(text: str) -> dict[str, str]:
    """A SKILL.md's frontmatter, parsed strictly: the file starts with a --- line, a YAML mapping and a ---
    line, which holds exactly a nonempty one-line name and description; otherwise a clear failure."""
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if match is None:
        raise ValueError("SKILL.md does not start with frontmatter between --- lines")
    try:
        value = yaml.safe_load(match.group(1))
    except yaml.YAMLError as error:
        raise ValueError(f"SKILL.md's frontmatter is not valid YAML: {error}") from error
    if not isinstance(value, dict) or set(value) != {"name", "description"}:
        raise ValueError(f"SKILL.md's frontmatter must hold exactly name and description, not {value!r}")
    for key in ("name", "description"):
        if not isinstance(value[key], str) or not value[key].strip() or "\n" in value[key]:
            raise ValueError(f"SKILL.md's {key} must be one nonempty line of text, not {value[key]!r}")
    return value


def skill_text(
    task: TaskDefinition, description: str, body: str, fields: Sequence[str] | None = None, orders: dict[str, str | None] | None = None, names: Sequence[str] = (), decline: bool = False,
    name: str | None = None,
) -> str:
    """The task's SKILL.md: its ``description``, ``body`` (what to do, in plain English), then the answer's
    shape (its output's ``fields``, or all of them, without descriptions naming any of ``names``), the order
    of each list ``orders`` names, and, for a task with a case to ``decline``, how to decline."""
    schema = unnamed(output_schema(task.output_type), names)
    if fields is not None:
        schema = {**schema, "properties": {name: schema["properties"][name] for name in fields}, "required": [name for name in schema.get("required", []) if name in fields]}
    rules = [order_rule(name, key) for name, key in (orders or {}).items()]
    text = SKILL.format(
        frontmatter=yaml.safe_dump({"name": name or task.id, "description": check_description(task, description)}, sort_keys=False, allow_unicode=True, width=10000),
        title=(name or task.id).replace("-", " ").capitalize(),
        body=body.strip(),
        shape=unquoted(json.dumps(_shape(schema), indent=2)),
        fields="\n".join(_fields(schema)),
        order="".join(f"\n{rule}\n" for rule in rules),
        decline=DECLINE if decline else "",
    )
    skill_frontmatter(text)
    return text


# ---------------------------------------------------------------------------------------------------
# A task: tasks/<plugin>/, self-contained, and all a run reads. skill/<task>/SKILL.md the general how-to;
# use-cases/NNN.json each case, {"prompt": the whole message the agent gets, "verifier":
# "verifiers/verifier_NNN.py"}; and that verifier, standard-library Python holding EXPECTED and check(workspace).


def task_folder(plugin: str) -> Path:
    """tasks/<plugin>/, which must hold use cases: a clear failure for any other folder."""
    folder = TASKS / plugin
    if not (folder / "use-cases").is_dir():
        made = (CASES / f"{plugin}.json").is_file()
        why = f"it is not made yet: make it from cases/{plugin}.json with make_cases.py 'move=[{plugin}]'" if made else "there is no such task"
        raise FileNotFoundError(f"tasks/{plugin}/ has no use-cases/: {why}")
    return folder


def task_code_hash(plugin: str) -> str:
    """Which task a run was made with: the code hash (code_hash) of tasks/<plugin>/."""
    return code_hash(task_folder(plugin))


def task_code_hashes() -> dict[str, str]:
    """Every made task's task_code_hash, from one listing of tasks/ (the dashboard checks every run against them)."""
    folders: dict[str, list[str]] = {}
    for name in tracked(TASKS):
        folders.setdefault(name.split("/")[1], []).append(name)
    return {plugin: digest(paths, f"tasks/{plugin}/") for plugin, paths in folders.items() if (TASKS / plugin / "use-cases").is_dir()}


def benchmark_version() -> str:
    """Which benchmark a run was made with: pyproject.toml's version, bumped when a change can alter a run's result."""
    return tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]


def code_hash(*places: Path) -> str:
    """The first 8 hex digits of a SHA-256 over the git-tracked files of ``places`` (folders or files, ``git
    ls-files``), each as its path (relative to the one folder hashed, or else to the repository root) and its
    working-tree bytes, in sorted order. Untracked files cannot change it."""
    paths = tracked(*places)
    if not paths:
        raise ValueError(f"{', '.join(str(place.relative_to(ROOT)) for place in places)} has no git-tracked files to hash")
    return digest(paths, places[0].relative_to(ROOT).as_posix() + "/" if len(places) == 1 and places[0].is_dir() else "")


def tracked(*places: Path) -> list[str]:
    """The git-tracked files of ``places``, as paths relative to the repository root, sorted."""
    listed = subprocess.run(["git", "ls-files", "-z", "--", *(str(place.relative_to(ROOT)) for place in places)], cwd=ROOT, capture_output=True, check=True).stdout
    return sorted(name.decode() for name in listed.split(b"\0") if name)


def digest(paths: list[str], base: str) -> str:
    """code_hash's digest of ``paths``, each named without ``base``."""
    hashed = hashlib.sha256()
    for name in paths:
        hashed.update(name.removeprefix(base).encode() + b"\0" + (ROOT / name).read_bytes() + b"\0")
    return hashed.hexdigest()[:8]


@dataclass(frozen=True)
class UseCase:
    """One case of a task: tasks/<plugin>/use-cases/<id>.json."""

    plugin: str
    id: str
    prompt: str
    verifier: Path  # relative to the task's folder

    @property
    def skill(self) -> Path:
        [path] = (TASKS / self.plugin / "skill").glob("*/SKILL.md")
        return path
    # The files the agent's workspace starts with: each workspace path and its stored file, relative to the task's folder.
    files: tuple[tuple[str, Path], ...] = ()
    # The internet hosts its run may reach (plugins.egress); none by default.
    hosts: tuple[str, ...] = ()


# A hostname: dot-separated labels of lowercase letters, digits and inner hyphens, its last one not all digits (no IPv4 address).
HOSTNAME = re.compile(r"(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z](?:[a-z0-9-]{0,61}[a-z0-9])?")


def use_cases(plugin: str) -> list[UseCase]:
    """A task's cases, each with exactly the keys prompt and verifier, and maybe files: {workspace path: a
    stored file under use-cases/files/}, both relative and inside the workspace and the task, and hosts:
    the hostnames its run may reach, each a name (no wildcard, no IP address)."""
    folder = task_folder(plugin)
    cases = []
    for path in sorted((folder / "use-cases").glob("*.json")):
        value = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(value, dict) or set(value) - {"files", "hosts"} != {"prompt", "verifier"} or not all(isinstance(value[key], str) for key in ("prompt", "verifier")):
            raise ValueError(f"{path} must be exactly {{\"prompt\": <text>, \"verifier\": <path>}}, maybe with \"files\" and \"hosts\"")
        files = value.get("files", {})
        if not isinstance(files, dict) or not all(isinstance(name, str) and isinstance(stored, str) for name, stored in files.items()):
            raise ValueError(f"{path}: files must map workspace paths to stored files")
        for name, stored in files.items():
            if Path(name).is_absolute() or ".." in Path(name).parts or not Path(stored).parts[:2] == ("use-cases", "files"):
                raise ValueError(f"{path}: files maps {name!r} to {stored!r}; a workspace path is relative, and a stored file is under use-cases/files/")
            if not (folder / stored).resolve().is_relative_to(folder.resolve()) or not (folder / stored).is_file():
                raise ValueError(f"{path}: {stored} is no file of the task")
        hosts = value.get("hosts", [])
        if not isinstance(hosts, list) or not hosts and "hosts" in value or len(set(hosts)) != len(hosts) or not all(isinstance(host, str) and HOSTNAME.fullmatch(host) for host in hosts):
            raise ValueError(f"{path}: hosts must be a non-empty list of distinct lowercase hostnames, with no wildcard and no IP address: {hosts!r}")
        cases.append(UseCase(plugin, path.stem, value["prompt"], Path(value["verifier"]), tuple((name, Path(stored)) for name, stored in sorted(files.items())), tuple(hosts)))
    return cases


def _skill_read(name: ast.Name, parent: dict[ast.AST, ast.AST]) -> bool:
    """Whether the name __file__ stands in Path(__file__).parents[1] / "skill": the task's own skill folder."""
    call = parent.get(name)
    attribute = parent.get(call)
    subscript = parent.get(attribute)
    division = parent.get(subscript)
    return (
        isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id == "Path" and call.args == [name] and not call.keywords
        and isinstance(attribute, ast.Attribute) and attribute.attr == "parents" and isinstance(subscript, ast.Subscript) and subscript.value is attribute
        and isinstance(subscript.slice, ast.Constant) and subscript.slice.value == 1
        and isinstance(division, ast.BinOp) and isinstance(division.op, ast.Div) and division.left is subscript
        and isinstance(division.right, ast.Constant) and division.right.value == "skill"
    )


def _main_guard(node: ast.stmt) -> bool:
    """Whether ``node`` is ``if __name__ == "__main__":`` with no else."""
    test = node.test if isinstance(node, ast.If) else None
    return (
        isinstance(test, ast.Compare) and isinstance(test.left, ast.Name) and test.left.id == "__name__" and len(test.ops) == 1
        and isinstance(test.ops[0], ast.Eq) and isinstance(test.comparators[0], ast.Constant) and test.comparators[0].value == "__main__" and not node.orelse
    )


def load_verifier(path: Path) -> Any:
    """A case's verifier file, imported, once it is shown to follow the rule: at module level only a
    docstring, standard-library imports (none relative, and nothing touching sys.path), the one assignment
    of EXPECTED, the one ``def check(workspace):`` and ``if __name__ == "__main__":``; nothing else.
    Otherwise a clear failure. Its check is called through :func:`run_check`."""
    tree = ast.parse(path.read_text(encoding="utf-8"), str(path))
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and (node.level or node.module is None):
            raise ValueError(f"{path} uses a relative import: a verifier imports only the standard library")
        names = [alias.name for alias in node.names] if isinstance(node, ast.Import) else [node.module] if isinstance(node, ast.ImportFrom) else []
        if outside := [name for name in names if name.split(".")[0] not in sys.stdlib_module_names]:
            raise ValueError(f"{path} imports {', '.join(outside)}: a verifier imports only the standard library")
        if isinstance(node, ast.Attribute) and node.attr == "path" and isinstance(node.value, ast.Name) and node.value.id == "sys":
            raise ValueError(f"{path} touches sys.path: a verifier imports only the standard library")
    # A check may read the task's own skill resources, only as Path(__file__).parents[1] / "skill" / ...; no
    # absolute path and no "..".
    parent = {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id == "__file__" and not _skill_read(node, parent):
            raise ValueError(f"{path} line {node.lineno}: a verifier names __file__ only as Path(__file__).parents[1] / \"skill\" / ..., its task's skill folder")
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and (re.match(r"^/(Users|var|private|tmp|home|Volumes|etc)/", node.value) or ".." in node.value.split("/")):
            raise ValueError(f"{path} line {node.lineno}: a verifier reads nothing outside its task: no absolute path and no ..")
    body = tree.body[1:] if tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(tree.body[0].value, ast.Constant) and isinstance(tree.body[0].value.value, str) else tree.body
    expected = [node for node in body if isinstance(node, ast.Assign) and [type(target) for target in node.targets] == [ast.Name] and node.targets[0].id == "EXPECTED"]
    checks = [node for node in body if isinstance(node, ast.FunctionDef) and node.name == "check"]
    guards = [node for node in body if _main_guard(node)]
    others = [node for node in body if not isinstance(node, (ast.Import, ast.ImportFrom)) and node not in expected + checks + guards]
    if others:
        raise ValueError(f"{path} line {others[0].lineno}: a verifier holds at module level only imports, EXPECTED, def check(workspace) and the __main__ guard")
    if len(expected) != 1:
        raise ValueError(f"{path} must assign EXPECTED once at module level: a verifier holds the case's expected answer")
    if len(checks) != 1:
        raise ValueError(f"{path} must define one module-level `def check(workspace):`")
    if len(guards) > 1:
        raise ValueError(f"{path} has more than one `if __name__ == \"__main__\":`")
    args = checks[0].args
    if [arg.arg for arg in args.posonlyargs + args.args] != ["workspace"] or args.vararg or args.kwarg or args.kwonlyargs or args.defaults:
        raise ValueError(f"{path}: check must take exactly one argument, workspace: `def check(workspace):`")
    spec = importlib.util.spec_from_file_location(f"verifier_{path.parent.parent.name}_{path.stem}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_check(verifier: Any, workspace: Path) -> dict[str, Any]:
    """A loaded verifier's check(workspace), returned as is, which must be exactly {"correct": bool, "reason": str}."""
    verdict = verifier.check(workspace)
    if not isinstance(verdict, dict) or set(verdict) != {"correct", "reason"} or not isinstance(verdict["correct"], bool) or not isinstance(verdict["reason"], str):
        raise TypeError(f'{verifier.__file__}: check(workspace) must return {{"correct": bool, "reason": str}}, not {verdict!r}')
    return verdict
