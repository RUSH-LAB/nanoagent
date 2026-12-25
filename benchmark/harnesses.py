"""The coding harnesses: how the benchmark runs one, and the runners of claude, codex, hermes and dsh
(pi's is pi-runner/, in JavaScript).

A runner is a process speaking one JSONL protocol: it reads one request line, ``{"protocol":
"taskbench.runner.v1", "request": {"input", "workspace", ...}, "options": {...}}``, prints progress
events as they happen and ends with one ``done`` event, carrying the harness's version, answer, usage
and standard profile (``metrics``, a profiler.RunProfile), or one ``error`` event. ``python harnesses.py
<name>`` runs runner <name>. The progress events:

  * ``prompt``: the exact text it hands the harness;
  * ``call``: a model call's response begins; the ``delta`` (``kind`` content or reasoning) and ``tool``
    (a call and its result) events after it are that response's, until the next ``call``;
  * ``tool_start``: a tool starts;
  * ``note``: what the harness did besides (``kind``, one of :data:`NOTES`): a turn it ``injected``
    (``source``: user, system or developer), a model or API ``error``, a request it tried again
    (``retry``), a ``compaction`` of its context;
  * ``step``: a step's profile;
  * ``subagent_start``: a subagent starts, with its own ``id``, the ``tool_call_id`` of the call that
    started it and the ``task`` it was given;
  * ``subagent_end``: a subagent finishes, with its ``id`` and its final result (``output``).

Any of them may carry ``parent``, the id of the subagent it belongs to (a ``subagent_start``'s, the
subagent that started it), and ``at``, when it happened (seconds since the epoch), when the runner
reports it after the fact from the harness's own record. A runner keeps the harness's own records in the run's ``raw`` folder (option ``raw``), byte for
byte: its stdout, and its session files.

Every runner reaches its model through OpenRouter: Claude Code through its Anthropic-compatible API,
Codex through its Responses API (the only one Codex speaks), Hermes and dsh (pi-ai's OpenRouter
route) through its chat completions. Each harness runs in a sandbox of its own (macOS's seatbelt, Linux's bubblewrap)
(:func:`coding_environment`): its workspace, a private home, the runtimes it needs, and nothing of
other runs or the caller's home, no other process; no network but its model proxy and, through plugins.egress, its case's hosts.
"""

from __future__ import annotations

import asyncio
import contextlib
import filecmp
import inspect
import json
import logging
import os
import re
import select
import shlex
import shutil
import signal
import socket
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Callable, Sequence
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import dataclass
from datetime import datetime
from importlib.metadata import version as installed_version
from pathlib import Path
from typing import Any, TextIO
from urllib.parse import urlsplit

from profiler import RunProfile, StepProfile, StreamProfiler, accumulate_usage, messages_usage

HERE = Path(__file__).resolve().parent
# The npm harnesses, as install.sh installs them from harnesses-npm/package-lock.json: each one's package, by its bin.
NPM = HERE / "harnesses-npm/node_modules"
NPM_PACKAGES = {"claude": "@anthropic-ai/claude-code", "codex": "@openai/codex", "dsh": "@deepseek-ai/dsh"}
PROTOCOL = "taskbench.runner.v1"
STDERR_LIMIT = 64 * 1024
# The longest line a runner may print: an event with a picture the agent looked at is several MB.
STREAM_LIMIT = 64 * 1024 * 1024
OPENROUTER_HOST = "openrouter.ai"
# The kinds of note a runner reports (see the module header).
NOTES = {"injected", "error", "retry", "compaction"}

# ---------------------------------------------------------------------------------------------------
# The benchmark's side: launching a runner and reading its events.


@dataclass(frozen=True)
class RunnerResult:
    answer: str
    # The version of the harness that ran, as its runner reports it: the release it launched.
    version: str
    usage: dict[str, int]
    error: str | None
    profile: dict[str, Any] | None


class RunnerError(RuntimeError):
    def __init__(self, message: str, *, version: str | None = None) -> None:
        super().__init__(message)
        # The harness's version, when the runner reported it before failing.
        self.version = version


def _done(event: dict[str, Any]) -> RunnerResult:
    answer, version = event.get("answer"), event.get("version")
    if not isinstance(answer, str) or not isinstance(version, str) or not version:
        raise RunnerError("done event needs string answer and version")
    usage = event.get("usage", {})
    if not isinstance(usage, dict) or any(not isinstance(value, int) for value in usage.values()):
        raise RunnerError("done event usage must map strings to integers")
    error, profile = event.get("error"), event.get("metrics")
    if error is not None and not isinstance(error, str) or profile is not None and not isinstance(profile, dict):
        raise RunnerError("done event error must be a string and metrics an object, or null")
    return RunnerResult(answer, version, dict(usage), error, profile)


def _progress(event: dict[str, Any]) -> dict[str, Any]:
    kind = event.get("type")
    required = {
        "prompt": {"text": str},
        "call": {},
        "delta": {"kind": str, "text": str},
        "tool": {"id": str, "name": str, "output": str, "is_error": bool},
        "tool_start": {"id": str, "name": str},
        "note": {"kind": str, "text": str},
        "step": {"step": int, "usage": dict},
        "subagent_start": {"id": str, "tool_call_id": str, "task": str},
        "subagent_end": {"id": str, "output": str},
    }.get(kind)
    if required is None or any(not isinstance(event.get(key), type_) for key, type_ in required.items()):
        raise RunnerError(f"runner emitted an invalid {kind!r} event")
    if kind == "note" and event["kind"] not in NOTES:
        raise RunnerError(f"runner emitted a note of unknown kind {event['kind']!r}")
    return event


class SubprocessRunner:
    """One runner process per request: ``prefix`` (its sandbox) then ``command``, given ``options``."""

    def __init__(self, name: str, command: Sequence[str], *, cwd: Path, options: dict[str, Any], prefix: Sequence[str], env: dict[str, str]) -> None:
        self.name, self.command, self.cwd, self.options = name, [*prefix, *command], cwd, options
        self.env = env

    async def run(self, workspace: Path, prompt: str, emit: Callable[[dict[str, Any]], None]) -> RunnerResult:
        process = await asyncio.create_subprocess_exec(
            *self.command,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=self.cwd,
            env=self.env,
            # A process group of its own, stopped whole once it ends, so no child it started outlives it.
            start_new_session=True,
            limit=STREAM_LIMIT,
        )
        stderr_task = asyncio.create_task(_tail(process.stderr))
        result: RunnerResult | None = None
        failure: RunnerError | None = None
        try:
            request = {"input": prompt, "messages": [], "instructions": "", "metadata": None, "workspace": str(workspace)}
            process.stdin.write((json.dumps({"protocol": PROTOCOL, "request": request, "options": self.options}) + "\n").encode())
            await process.stdin.drain()
            process.stdin.close()
            while line := await process.stdout.readline():
                try:
                    event = json.loads(line)
                except (UnicodeDecodeError, json.JSONDecodeError) as error:
                    raise RunnerError("runner emitted invalid JSON") from error
                if not isinstance(event, dict):
                    raise RunnerError("runner event must be a JSON object")
                if result is not None or failure is not None:
                    raise RunnerError("runner emitted data after a terminal event")
                if event.get("type") == "done":
                    result = _done(event)
                elif event.get("type") == "error":
                    failure = RunnerError(str(event.get("error")), version=event.get("version"))
                else:
                    emit(_progress(event))
            status = await process.wait()
            stderr = await stderr_task
            Path(self.options["raw"], "stderr" if self.name == "pi" else "runner.stderr").write_text(stderr, encoding="utf-8")
            if failure is not None:
                raise failure
            if status != 0 or result is None:
                if stderr:
                    logging.warning("%s runner stderr: %s", self.name, stderr[-STDERR_LIMIT:])
                raise RunnerError(f"{self.name} runner exited with status {status}" + ("" if result else " and no done event"))
            return result
        finally:
            await _stop(process)
            if not stderr_task.done():
                stderr_task.cancel()
            await asyncio.gather(stderr_task, return_exceptions=True)


async def _tail(stream: asyncio.StreamReader) -> str:
    tail = bytearray()
    while chunk := await stream.read(8192):
        tail.extend(chunk)
    return tail.decode(errors="replace").strip()


async def _stop(process: asyncio.subprocess.Process) -> None:
    """Stop the runner and everything in its process group, even once it has exited."""
    with contextlib.suppress(ProcessLookupError, PermissionError):
        os.killpg(process.pid, signal.SIGTERM)
    try:
        await asyncio.wait_for(process.wait(), timeout=2.0)
    except TimeoutError:
        process.kill()
    with contextlib.suppress(ProcessLookupError, PermissionError):
        os.killpg(process.pid, signal.SIGKILL)
    await process.wait()


# ---------------------------------------------------------------------------------------------------
# The sandbox a harness runs in.

MACOS_SYSTEM = (
    "/usr", "/bin", "/sbin", "/System", "/Library", "/etc", "/var/db/timezone", "/dev",
    # The links /bin/sh and xcode-select (behind /usr/bin's developer tools: git, make, cc) read, which may not
    # exist: each must answer that it does not, not that it may not be looked at.
    "/var/select", "/var/db/xcode_select_link",
    # Homebrew's prefix: /opt/homebrew on Apple silicon, /usr/local on Intel. Node reads the openssl.cnf
    # of the OpenSSL it links: @3, or @4 since Homebrew moved node to it.
    *(
        f"{prefix}/{folder}"
        for prefix in ("/opt/homebrew", "/usr/local")
        for folder in ("Cellar", "bin", "etc/ca-certificates", "etc/openssl@3", "etc/openssl@4", "lib", "opt", "share")
    ),
)


def _quoted(path: Path) -> str:
    return '"' + str(path).replace("\\", "\\\\").replace('"', '\\"') + '"'


def _spellings(path: Path) -> set[Path]:
    """``path`` as given and as each link on it resolves in turn, to its real path (/etc/hosts, then
    /private/etc/hosts). The sandbox checks a path as it is spelled, so a path through a link (the
    minor-version link uv's Python installs are named by, a venv's python, /etc, /var) is allowed only when
    every spelling is."""
    spellings = {path}
    while link := next((prefix for prefix in [*reversed(path.parents), path] if prefix.is_symlink()), None):
        path = Path(os.path.normpath(link.parent / os.readlink(link)), path.relative_to(link))
        spellings.add(path)
    return spellings


# LibreOffice in a run: always without a window, with its profile in the run's own home and its Unix socket, which it
# would bind in /tmp, in the run's temp folder. The folder is given relative to where it is called: with its whole path
# the socket's name is over macOS's 103 bytes, and LibreOffice then ends without a word.
LIBREOFFICE = """#!/bin/sh
up=. at=$(pwd -P)
while [ "$at" != "{private}" ]; do
    [ -n "$at" ] || {{ echo "soffice: call it from the working folder or one in it" >&2; exit 1; }}
    up=$up/.. at=${{at%/*}}
done
exec "{office}" "-env:UserInstallation=file://{private}/home/.config/libreoffice" "-env:OSL_SOCKET_PATH=$up/tmp" --headless "$@"
"""


def coding_environment(workspace: Path, private: Path, *, time_zone: str, credentials: dict[str, str], proxy: str, egress: str, venv: Path | None = None, reads: Sequence[Path] = (), raw: Path | None = None, office: Path | None = None) -> tuple[list[str], dict[str, str]]:
    """The sandbox prefix and environment for a harness: it writes its workspace, the home, temp and bin
    folders it gets in ``private`` (the run's own short folder, run.work_use_case) and the run's ``raw``
    folder (where its runner keeps the harness's own records), reads the runtimes, ``reads`` and this
    checkout's runners (with the npm harnesses' installed packages), and gets the variables ``credentials``
    gives (the run's own token for its model proxy, never the OpenRouter key), ``time_zone`` as its clock's (TZ) and none of this process's. Nothing else exists, as it sees it: any other path, there or
    not, answers that it is missing, whatever is asked of it (read, list, stat, test). Of the folders above
    the ones it reads only each one's own metadata is seen, so a path through it resolves, and only "/" is
    listed: dyld opens it to find the system's shared library cache, and no process starts without it.
    It can list no process and read no process's arguments, its own included, and on macOS it can have the system open nothing (`open`). It connects only to two ports of localhost: ``proxy``'s, its
    model proxy, and ``egress``'s, the HTTPS proxy (plugins.egress) that is its only way to the internet, given as HTTPS_PROXY (Node too, with NODE_USE_ENV_PROXY); plain
    HTTP, never let through, fails to resolve. ``venv``, the task's Python environment, is readable, active
    and first on PATH, so its python and tools are the ones run. This is macOS's profile; Linux's sandbox (:func:`bubblewrap`) keeps the same
    guarantees with mount, process and network namespaces, where a folder above the ones it reads holds only them."""
    executable = shutil.which({"darwin": "sandbox-exec", "linux": "bwrap"}.get(sys.platform, ""))
    if executable is None:
        raise RuntimeError("the benchmark's harness sandbox is macOS's sandbox-exec or Linux's bubblewrap (sudo apt install bubblewrap), which this machine does not have")
    workspace, private = workspace.resolve(strict=True), private.resolve(strict=True)
    home, temp, bin_folder = (private / name for name in ("home", "tmp", "bin"))
    for folder in (home, temp, bin_folder):
        folder.mkdir()
    # The runners and their runtimes: of benchmark/, only the files and folders they read (run.RUNNER).
    readable = {
        *reads, Path(sys.base_prefix), Path(sys.prefix), Path(sys._base_executable).parent.parent,
        HERE / "harnesses.py", HERE / "profiler.py", HERE / "pi-runner/dist", HERE / "pi-runner/node_modules", HERE / "pi-runner/package.json", NPM,
    }
    search = [*([] if venv is None else [venv / "bin"]), bin_folder, Path(sys.executable).parent, Path(sys.base_prefix) / "bin"]
    if venv is not None:
        readable.add(venv)
    if node := shutil.which("node"):
        node_bin = Path(node).resolve(strict=True).parent
        search.insert(1, node_bin)
        # A user-installed Node distribution (e.g. nvm) carries npm alongside Node.
        readable |= {Path(node), node_bin.parent if node_bin.name == "bin" and (node_bin.parent / "lib/node_modules/npm").is_dir() else Path(node).resolve()}
    if office is not None:
        # LibreOffice, as soffice and libreoffice (LIBREOFFICE), its files readable.
        readable.add(office.parents[2] if sys.platform == "darwin" else office)
        for name in ("soffice", "libreoffice"):
            (bin_folder / name).write_text(LIBREOFFICE.format(private=private, office=office), encoding="utf-8")
            (bin_folder / name).chmod(0o755)
    env = dict(credentials)
    if sys.platform == "darwin":
        # macOS's developer tools in /usr/bin (git, make, cc) are xcrun shims, which write a lookup cache in the
        # system's temp folder on every call (an error line each, as the sandbox hides it) and run the tool with
        # TMPDIR set to that folder: the tools themselves, in the active developer folder, come before /usr/bin,
        # with the SDK the shim would give them.
        developer = Path(subprocess.run(["xcode-select", "--print-path"], capture_output=True, text=True, check=True).stdout.strip())
        sdk = subprocess.run(["xcrun", "--show-sdk-path"], capture_output=True, text=True, check=True).stdout.strip()
        readable.add(developer)
        search += map(Path, ("/opt/homebrew/bin", "/usr/local/bin", developer / "usr/bin", "/usr/bin", "/bin", "/usr/sbin", "/sbin"))
        env["SDKROOT"] = sdk
    else:
        search += map(Path, ("/usr/local/bin", "/usr/bin", "/bin", "/usr/sbin", "/sbin"))
    env.update(
        PATH=os.pathsep.join(map(str, dict.fromkeys(search))),
        HOME=str(home),
        TZ=time_zone,
        TMPDIR=str(temp),
        TMP=str(temp),
        TEMP=str(temp),
        TMPPREFIX=str(temp / "zsh"),
        CLAUDE_CODE_TMPDIR=str(temp),
        XDG_CONFIG_HOME=str(home / ".config"),
        XDG_CACHE_HOME=str(home / ".cache"),
        NODE_USE_ENV_PROXY="1",
        NO_PROXY="127.0.0.1,localhost",
        no_proxy="127.0.0.1,localhost",
        HTTPS_PROXY=egress,
        https_proxy=egress,
    )
    if venv is not None:
        env["VIRTUAL_ENV"] = str(venv)
    writable = [workspace, home, temp, bin_folder, *([] if raw is None else [raw.resolve(strict=True)])]
    if sys.platform == "linux":
        return bubblewrap(executable, [path for path in readable if path.exists()], writable, private, workspace, (proxy, egress)), env
    reads = [path for path in readable if path.exists()] + writable + list(map(Path, MACOS_SYSTEM))
    reads = sorted({spelling for path in reads for spelling in _spellings(Path(os.path.abspath(path)))})
    # Every folder above them, itself, not its entries: its metadata, so a path through it resolves.
    above = sorted({parent for path in reads for parent in path.parents})
    profile = [
        "(version 1)",
        "(allow default)",
        # No network but its model proxy and egress, on localhost: no DNS, no other local service.
        "(deny network-outbound)",
        "(allow network-outbound " + " ".join(f'(remote ip "localhost:{urlsplit(url).port}")' for url in (proxy, egress)) + ")",
        # And the Unix sockets in the folders it writes (a Python multiprocessing manager's, in its temp folder).
        "(allow network-outbound " + " ".join(f"(remote unix-socket (subpath {_quoted(path)}))" for path in writable) + ")",
        # Every file it may not read does not exist, as it sees it: a path outside answers as a missing one
        # does, whether or not it is there, and a harness looking for a file above its folders (a .git, a
        # package.json) finds none.
        "(deny file-read* file-test-existence (with errno ENOENT))",
        "(deny file-write* process-info* signal)",
        "(allow process-info* (target self))",
        # No other process's argv, name or id: the kernel's process table and arguments (sysctl kern.proc.*,
        # kern.procargs2, which no process-info rule covers) and sysmond, which pgrep asks for every process.
        '(deny sysctl-read (sysctl-name-prefix "kern.proc"))',
        '(deny mach-lookup (global-name "com.apple.sysmond"))',
        # No program or window opened on the desktop: `open` asks the system to start it, outside this sandbox.
        "(deny lsopen)",
        "(allow signal (target same-sandbox))",
        # "/" whole, its entries' names (the system's top folders): dyld aborts every process it cannot open it in.
        '(allow file-read* file-test-existence (literal "/") ' + " ".join(f"(subpath {_quoted(path)})" for path in reads) + ")",
        "(allow file-read-metadata file-test-existence " + " ".join(f"(literal {_quoted(path)})" for path in above) + ")",
        '(allow file-write* (literal "/dev/null") ' + " ".join(f"(subpath {_quoted(path)})" for path in writable) + ")",
    ]
    return [executable, "-p", "\n".join(profile)], env


# The system's folders a Linux harness reads, as macOS's are MACOS_SYSTEM's.
LINUX_SYSTEM = ("/usr", "/bin", "/sbin", "/lib", "/lib64", "/etc")


def _relay(one, other):
    """Copy bytes both ways between two sockets until either side closes or resets, then close both."""
    with one, other:
        while True:
            for source in select.select([one, other], [], [])[0]:
                try:
                    data = source.recv(65536)
                    if not data:
                        return
                    (other if source is one else one).sendall(data)
                except (ConnectionResetError, BrokenPipeError):
                    return


def _bridge(server_class, address, connect):
    """A server at ``address``, serving in a thread of its own, relaying every connection to a new ``connect()``."""

    class Handler(socketserver.BaseRequestHandler):
        def handle(self):
            _relay(self.request, connect())

    server = server_class(address, Handler)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()


# What runs first in a Linux sandbox, which has only its own loopback: for each of its two local ports (its model
# proxy's and its egress proxy's: {port: unix socket}) a listener on 127.0.0.1:<port> that relays each connection
# to the port's unix socket, which the benchmark's side relays to the real port; then the runner (the rest of its
# arguments) as its child, its exit status.
LINUX_BRIDGE = """
import json, select, socket, socketserver, subprocess, sys, threading
{functions}
def unix(path):
    connection = socket.socket(socket.AF_UNIX)
    connection.connect(path)
    return connection
for port, path in json.loads(sys.argv[1]).items():
    _bridge(socketserver.ThreadingTCPServer, ("127.0.0.1", int(port)), lambda path=path: unix(path))
sys.exit(subprocess.call(sys.argv[2:]))
"""


def bubblewrap(executable: str, readable: list[Path], writable: list[Path], private: Path, workspace: Path, ports: tuple[str, str]) -> list[str]:
    """Linux's sandbox (coding_environment): bubblewrap with every namespace its own (user, mount, process, network,
    IPC, host name, cgroup), so the harness sees only its own processes and has only its own loopback; a read-only
    empty root holding only what it reads, bound read-only at every spelling (_spellings), so any other path is
    missing, and what it writes, bound writable; a minimal /dev with a /dev/shm of its own (Python multiprocessing's
    semaphores), gone with it; killed whole when its parent dies. Each of the two ports reaches it through a unix
    socket in the run's bridge folder, which this process relays to the port, for as long as it runs (a run is a
    process of its own)."""
    bridge = private / "bridge"
    bridge.mkdir()
    sockets = {}
    for url in ports:
        port = urlsplit(url).port
        sockets[port] = bridge / f"{port}.sock"
        _bridge(socketserver.ThreadingUnixStreamServer, str(sockets[port]), lambda port=port: socket.create_connection(("127.0.0.1", port)))
    reads = [*readable, *(path for path in map(Path, LINUX_SYSTEM) if path.exists()), bridge]
    binds = sorted({(spelling, path.resolve(strict=True)) for path in reads for spelling in _spellings(Path(os.path.abspath(path)))}, key=lambda bind: (len(bind[0].parts), bind[0]))
    command = [executable, "--unshare-all", "--die-with-parent", "--new-session", "--tmpfs", "/", "--dev", "/dev", "--tmpfs", "/dev/shm", "--proc", "/proc"]
    for spelling, real in binds:
        command += ["--ro-bind", str(real), str(spelling)]
    for path in writable:
        command += ["--bind", str(path), str(path)]
    script = LINUX_BRIDGE.format(functions=inspect.getsource(_relay) + inspect.getsource(_bridge))
    return [*command, "--remount-ro", "/", "--chdir", str(workspace), "--", sys.executable, "-I", "-c", script, json.dumps({str(port): str(path) for port, path in sockets.items()})]


# ---------------------------------------------------------------------------------------------------
# The runners' side: shared plumbing.


class HarnessFailure(RuntimeError):
    """A run that failed after its harness's version was known: the error event reports it."""

    def __init__(self, message: str, version: str | None) -> None:
        super().__init__(message)
        self.version = version


def emit(event: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(event, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def emit_step(step: StepProfile | None) -> None:
    if step is not None:
        emit({"type": "step", "step": step.step, "cost": 0.0, "usage": step.usage, "metrics": step.to_dict()})


def option(options: dict[str, Any], name: str) -> str | None:
    value = options.get(name)
    if value is not None and (not isinstance(value, str) or not value):
        raise ValueError(f"harness option {name} must be a non-empty string")
    return value


def required(options: dict[str, Any], name: str) -> str:
    value = option(options, name)
    if value is None:
        raise ValueError(f"the harness needs option {name}")
    return value


def input_modalities(options: dict[str, Any]) -> list[str]:
    """What the model takes as input (text, maybe image), as the run's config states it."""
    return required(options, "input_modalities").split(",")


def mcp_servers(options: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """The MCP servers of a variant (run.mcp_servers) and of the case's apps (apps.py), ``{name: {"command", "args"}}``, each started by the harness
    in its sandbox; often none. Every runner fails the run when one does not start."""
    value = option(options, "mcp_servers")
    return {} if value is None else json.loads(value)


def npm_version(harness: str) -> str:
    """The release of an npm harness installed in harnesses-npm/, from its package.json."""
    return json.loads((NPM / NPM_PACKAGES[harness] / "package.json").read_text(encoding="utf-8"))["version"]


def keep(source: Path, raw: Path) -> None:
    """Copy a harness's own record, a file or a folder, into the run's ``raw`` folder, byte for byte,
    before its private home is removed; checked byte for byte against the source."""
    target = raw / source.name
    if source.is_dir():
        shutil.copytree(source, target)
        pairs = [(path, target / path.relative_to(source)) for path in source.rglob("*") if path.is_file()]
    else:
        shutil.copyfile(source, target)
        pairs = [(source, target)]
    for original, copy in pairs:
        if not filecmp.cmp(original, copy, shallow=False):
            raise RuntimeError(f"the copy of {original} in raw/ differs from it")


def codex_catalog(command: Sequence[str], model: str, window: int, modalities: list[str]) -> dict[str, Any]:
    """A model catalog for Codex (model_catalog_json) naming ``model``, so Codex knows its context window
    instead of falling back to generic metadata it warns degrades it. The entry is the one model of Codex's
    bundled catalog on the plain Responses API with its ordinary tools (not responses-lite, not code mode,
    which are OpenAI's own), given ``model``'s slug, context window and input modalities (Codex offers its
    view_image tool only to a model that takes images)."""
    listed = subprocess.run([command[0], "debug", "models", "--bundled"], capture_output=True, text=True, check=True)
    plain = [item for item in json.loads(listed.stdout)["models"] if not item.get("use_responses_lite") and item.get("tool_mode") is None]
    if len(plain) != 1:
        raise RuntimeError(f"Codex's bundled catalog has {len(plain)} models on the plain Responses API, not one")
    entry = dict(plain[0])
    entry.update(slug=model, display_name=model, context_window=window, max_context_window=window, input_modalities=modalities)
    return {"models": [entry]}


def stream_child(argv: Sequence[str], *, cwd: Path, input_text: str, on_event: Callable[[dict[str, Any]], None], env: dict[str, str], tee: Path) -> tuple[int, str]:
    """Run a harness that prints one JSON event per line, passing each to ``on_event`` as it arrives and
    keeping its stdout byte for byte in ``tee`` and its stderr in ``stderr`` beside it; its exit status and the tail of its stderr. Whatever it
    leaves running in its group is killed."""
    child: subprocess.Popen[bytes] | None = None
    previous = signal.getsignal(signal.SIGTERM)
    with (tee.parent / "stderr").open("w+", encoding="utf-8") as stderr, tee.open("wb") as kept:
        try:
            child = subprocess.Popen(list(argv), cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=stderr, env=os.environ | env, start_new_session=True)

            def terminate(_signum: int, _frame: Any) -> None:
                if child is not None and child.poll() is None:
                    child.terminate()
                raise SystemExit(143)

            signal.signal(signal.SIGTERM, terminate)
            child.stdin.write(input_text.encode())
            child.stdin.close()
            for line in child.stdout:
                kept.write(line)
                kept.flush()
                on_event(json.loads(line))
            child.wait()
        finally:
            signal.signal(signal.SIGTERM, previous)
            if child is not None:
                # (macOS answers PermissionError, not ProcessLookupError, for a group of only exited processes.)
                with contextlib.suppress(ProcessLookupError, PermissionError):
                    os.killpg(child.pid, signal.SIGKILL)
                child.wait()
        stderr.seek(0)
        return child.returncode, stderr.read().strip()[-8000:]


def done(version: str, answer: str, profile: RunProfile, error: str | None, reported: dict[str, Any] | None) -> dict[str, Any]:
    return {
        "type": "done",
        "version": version,
        "answer": answer,
        "usage": profile.usage,
        "error": error,
        "metrics": profile.to_dict() | {"reported": reported},
    }


# ---------------------------------------------------------------------------------------------------
# claude: Claude Code with --output-format stream-json, the release harnesses-npm/ installs.
#
# Its events are relayed as they arrive and profiled. A model call starts when Claude Code has what it
# needs to make it (the run starting, or the last result of the tools it asked for), is recorded once
# its stream starts, and ends at its first tool call or its message_stop, whichever comes first. A
# subagent's start and end (task_started and task_notification, with its own id) are relayed as they
# arrive; its steps, which the stream leaves out, afterwards from its own session record
# (claude_subagent). The run's tokens are every model's in Claude Code's own account (modelUsage),
# which also holds the calls it makes outside the stream. The turns it injects (system reminders, a skill's SKILL.md after
# the Skill tool's result) are in no event it prints: run.py reads them from its requests as sent.


# Every kind of line Claude Code 2.1.332 prints in stream-json mode, by its type and, for system messages,
# subtype: the members of its StdoutMessage schema, the zod union the installed binary describes as
# "Everything the CLI writes to its output stream (stdout in stream-json mode)" (the published types,
# @anthropic-ai/claude-agent-sdk 0.3.332's sdk.d.ts StdoutMessage for claudeCodeVersion 2.1.332, hold 44 of
# its 77 kinds, leaving out command_lifecycle, task_summary and 31 others). On an upgrade, list that union's
# members again. The relay handles each one: the kinds below carry nothing the transcript needs, each for its
# reason; ClaudeRelay relays the others, and fails the run on a control_request, which no one would answer, and
# on any other kind.
CLAUDE_IGNORED = {
    ("system", "thinking_tokens"): "its running estimate of the thinking tokens; the thinking streams in stream_event",
    ("system", "background_tasks_changed"): "the set of its live background tasks, each started and ended by task_* events",
    ("system", "task_summary"): "a one-line progress phrase for a host to show",
    ("system", "post_turn_summary"): "a summary of a turn for a host to show",
    ("tool_progress", None): "a running tool's heartbeat; its whole result comes in its user message",
    ("tool_use_summary", None): "a line summing up tool calls whose calls and results come whole",
    ("system", "control_request_progress"): "the progress of a host's control request, which the run sends none of",
    ("control_response", None): "the reply to a host's control request, which the run sends none of",
    ("control_cancel_request", None): "the withdrawal of a control request, which the run sends none of",
    ("keep_alive", None): "a heartbeat with no payload",
    ("system", "local_command_output"): "the output of a slash command, which a person types; the run's prompt is none",
    ("system", "hook_started"): "a hook's run; what a hook adds to the context is in the requests run.py reads",
    ("system", "hook_progress"): "a hook's run; what a hook adds to the context is in the requests run.py reads",
    ("system", "hook_response"): "a hook's run; what a hook adds to the context is in the requests run.py reads",
    ("active_goal", None): "the state of a /goal hook",
    ("system", "plugin_install"): "plugin installation progress",
    ("auth_status", None): "login progress",
    ("rate_limit_event", None): "a subscription's rate limits",
    ("system", "session_state_changed"): "the session's idle or running state, for a host",
    ("system", "worker_shutting_down"): "a cloud worker's teardown",
    ("system", "inherited_asks_settled"): "a cloud worker's permission bookkeeping",
    ("system", "late_allow_not_run"): "a cloud worker's permission bookkeeping",
    ("system", "cloud_session_delta"): "a cloud session's status",
    ("system", "session_metadata"): "a cloud worker's session metadata",
    ("system", "turn_handoff_available"): "a cloud worker's offer to take over a turn",
    ("system", "files_persisted"): "files uploaded for a cloud session",
    ("system", "file_attachments_missing"): "files a message sent by reference over Remote Control",
    ("system", "commands_changed"): "the slash-command list",
    ("system", "elicitation_complete"): "an MCP server's URL elicitation done; a variant's servers ask for none",
    ("system", "notification"): "a notification line for a host, not sent to the model",
    ("system", "informational"): "a status banner for a host, not sent to the model",
    ("system", "instruction_size_warning"): "a warning for Claude Desktop that instruction files are large",
    ("system", "permission_check_status"): "an automatic permission check taking long, for a host to show",
    ("system", "permission_denied"): "a call denied without a prompt; the denial is that tool's result, in its user message",
    ("system", "memory_recall"): "memories surfaced into the context, which its requests carry, read by run.py",
    ("prompt_suggestion", None): "a predicted next user prompt",
    ("system", "mirror_error"): "a failed write to an SDK host's session store",
    ("transcript_mirror", None): "a write of the local session record, for an SDK host",
    ("system", "session_writes_lost"): "lines of its session record it could not save; the trace comes from this stream",
    ("conversation_reset", None): "a fresh transcript (/clear, plan-mode exit); the requests after it, read by run.py, carry the context left",
    ("autocompact_state", None): "its auto-compact settings; a compaction comes as compact_boundary",
    ("system", "per_turn_effort_changed"): "the server refused its per-turn effort message; the requests carry their effort",
    ("system", "code_change_published"): "a pull request the session opened, for a host",
    ("system", "vcs_state_changed"): "a repository change a shell command made; the command comes as any tool",
    ("system", "shell_cwd"): "the folder a shell call left its shell in, sent only to a host that asks",
    ("system", "feedback_draft_queued"): "a local feedback draft",
    ("system", "dev_intent"): "the kind of development work it detected, for a host's tooling",
    ("system", "task_list_statuses"): "task-list statuses for a host's panel; task tools come as any tool",
    ("system", "session_title_changed"): "the session's name",
    ("system", "turn_preempted"): "a turn stopped for a person's follow-up message, which the run sends none of",
    ("system", "peer_message_hold"): "another session's message held back, which never reaches the model",
    # The fate of a queued command. The -p prompt has no uuid, so it has none: these are a scheduler's fires
    # (wakeup_source loop_wakeup, a ScheduleWakeup's, with its scheduled_for; schedule_wakeup, a CronCreate
    # job's), whose prompt the next request carries as a turn it injected, which run.py reads.
    ("command_lifecycle", None): "a queued command's state: a scheduled prompt, which the next request carries",
    **{("system", f"ui_{name}"): "a plugin's push to a host's display" for name in ("invalidate", "log", "toast", "notify", "notify_cancel", "status", "panes", "placed", "scroll", "focus")},
}
# Every kind of event in a stream_event (its event), which Claude Code's schema does not define: the Messages API's
# raw stream events as the @anthropic-ai/sdk 0.128.0 bundled in Claude Code 2.1.332 yields them, which Claude Code
# passes through, and the ones it makes itself. That SDK yields the six of BetaRawMessageStreamEvent
# (resources/beta/messages/messages.d.ts), drops the API's ping and throws its error as an APIError (by their SSE
# event names, core/streaming), which Claude Code retries (an api_retry, relayed) or ends the run with (a failed
# result). Claude Code makes a ping itself after 30 s with no event (its stream heartbeat, heartbeatMs 30000), and a
# content_block_stop, message_delta or message_stop when it ends a stream it gave up on. An error is never passed
# through, but would fail the run with its message. On an upgrade of Claude Code, list them again, from the SDK
# version it bundles (its X-Stainless-Package-Version) and from the stream_events it builds itself.
CLAUDE_STREAM = {"message_start", "content_block_start", "content_block_delta", "content_block_stop", "message_delta", "message_stop", "ping", "error"}
# Every kind of delta of a content block (BetaRawContentBlockDelta, the same file) that carries nothing the
# transcript needs, each for its reason; text_delta and thinking_delta are relayed.
CLAUDE_DELTAS_IGNORED = {
    "input_json_delta": "a tool call's input, which its assistant message holds whole",
    "signature_delta": "a thinking block's signature",
    "citations_delta": "a citation of a text block, whose text comes in its text_delta",
    "compaction_delta": "a server-side compaction's summary, which the run's requests carry after it",
}


class ClaudeRelay:
    def __init__(self) -> None:
        self.profiler = StreamProfiler(clock=time.perf_counter)
        self.calls: dict[str, dict[str, Any]] = {}
        self.calling = False
        # When Claude Code asked for the next call: its tools done, it sends their results at once.
        self.asked: float | None = None
        self.result: dict[str, Any] | None = None
        self.version: str | None = None
        self.raw_usage: dict[str, Any] = {}
        # Each subagent's id, by the id of the call that started it.
        self.subagents: dict[str, str] = {}
        # When each subagent that finished did, by its id.
        self.finished: dict[str, float] = {}
        # The ids of the tasks Claude Code ran besides subagents (shell commands, monitors, ...).
        self.background_tasks: set[str] = set()
        self.session: str | None = None
        self.mcp: dict[str, str] = {}

    def start_call(self, at: float | None = None) -> None:
        emit_step(self.profiler.model_start(at))
        self.calling = True

    def __call__(self, event: dict[str, Any]) -> None:
        kind, subtype = event.get("type"), event.get("subtype")
        if kind == "result":
            self.result = event
            return
        if (kind, subtype) in CLAUDE_IGNORED:
            return
        if kind == "control_request":
            raise RuntimeError(f"Claude Code asked its host a control request, which a -p run has no one to answer: {json.dumps(event)[:500]}")
        parent = event.get("parent_tool_use_id")
        if parent is not None and parent not in self.subagents:
            raise RuntimeError(f"Claude Code printed a {kind} event under call {parent}, which started no subagent: {json.dumps(event)[:500]}")
        nested = {} if parent is None else {"parent": self.subagents[parent]}
        if kind == "system" and subtype == "compact_boundary":
            emit({"type": "note", "kind": "compaction", "text": json.dumps(event.get("compact_metadata")), **nested})
        elif kind == "system" and subtype == "api_retry":
            emit({"type": "note", "kind": "retry", "text": json.dumps({k: v for k, v in event.items() if k not in {"type", "subtype", "session_id", "uuid"}}), **nested})
        elif kind == "system" and subtype == "status":
            # A request being made or the permission mode changing, Claude Code's own state, but for a compaction that failed.
            if event.get("compact_result") == "failed":
                emit({"type": "note", "kind": "error", "text": f"Claude Code's compaction failed: {event.get('compact_error')}", **nested})
        elif kind == "system" and subtype in {"model_refusal_fallback", "model_refusal_no_fallback"}:
            # The model refused a request: Claude Code retracts the refused reply and, with a fallback, swaps the model.
            emit({"type": "note", "kind": "error", "text": json.dumps({k: v for k, v in event.items() if k not in {"type", "session_id", "uuid"}}), **nested})
        elif kind == "system" and subtype == "task_started" and event.get("task_type") == "local_agent":
            if event["tool_use_id"] not in self.calls:
                raise RuntimeError(f"Claude Code started subagent {event['task_id']} from call {event['tool_use_id']}, not one of the main agent's")
            self.subagents[event["tool_use_id"]] = event["task_id"]
            emit({"type": "subagent_start", "id": event["task_id"], "tool_call_id": event["tool_use_id"], "task": event["prompt"], "at": time.time()})
        elif kind == "system" and subtype == "task_notification" and event["tool_use_id"] in self.subagents:
            self.finished[event["task_id"]] = time.time()
        elif kind == "system" and subtype == "task_started":
            # Any other task Claude Code runs (a shell command, a monitor, ...): its call and result come as any
            # tool's, and the end it tells the model of is a turn it injects, which run.py reads from its requests.
            self.background_tasks.add(event["task_id"])
        elif kind == "system" and subtype in {"task_notification", "task_progress"} and event["task_id"] in self.background_tasks:
            pass
        elif kind == "system" and subtype == "task_updated" and (event["task_id"] in self.background_tasks or event["task_id"] in self.subagents.values()):
            # A change to one of those tasks, in its fields that changed (patch): is_backgrounded (a call moved
            # to the background, whose result, saying so, comes as any tool's), status (an end, or pending,
            # running, paused), end_time (when Claude Code learned of the end), total_paused_ms, error and
            # description. Claude Code tells the model of an end in a turn it injects, which run.py reads from
            # its requests: in the next call, or in a turn of its own, with its own init, after the last one ended.
            pass
        elif kind == "system" and subtype == "task_progress" and event["task_id"] in self.subagents.values():
            # A subagent's running totals and last tool: its steps come from its session record (claude_subagent).
            pass
        elif nested and kind in {"stream_event", "assistant", "user"}:
            # A subagent's own messages, which its session record holds whole (claude_subagent).
            pass
        elif kind == "system" and subtype == "init":
            self.version = event.get("claude_code_version")
            self.session = event["session_id"]
            # Each MCP server's name and status as Claude Code started it.
            self.mcp = {server["name"]: server["status"] for server in event.get("mcp_servers", [])}
            self.start_call()
        elif kind == "stream_event":
            self.stream(event["event"])
        elif kind == "assistant":
            for block in event["message"]["content"]:
                if block.get("type") == "tool_use":
                    self.profiler.model_end()
                    self.calls[block["id"]] = block
                    self.profiler.tool_start(block["id"], block["name"])
                    emit({"type": "tool_start", "id": block["id"], "name": block["name"]})
        elif kind == "user":
            content = event["message"]["content"]
            for block in content if isinstance(content, list) else []:
                if block.get("type") == "tool_result":
                    self.tool_result(block)
        else:
            raise RuntimeError(f"Claude Code printed an event of a kind the relay does not know: {json.dumps(event)[:500]}")

    def stream(self, event: dict[str, Any]) -> None:
        kind = event["type"]
        if kind not in CLAUDE_STREAM:
            raise RuntimeError(f"Claude Code streamed an event of a kind the relay does not know: {json.dumps(event)[:500]}")
        if kind == "message_start":
            if not self.calling:
                # The call was in flight from when it was asked for, so a run that ends after its tools has no call that never was.
                self.start_call(self.asked)
                self.asked = None
            self.raw_usage = dict(event.get("message", {}).get("usage") or {})
            emit({"type": "call"})
        elif kind == "error":
            raise RuntimeError(f"the model's stream failed: {json.dumps(event.get('error'))[:500]}")
        elif kind in {"ping", "content_block_start", "content_block_stop"}:
            # A heartbeat with no payload, and a content block's bounds: its deltas carry its text, and its
            # assistant message the block whole.
            pass
        elif kind == "content_block_delta":
            self.profiler.first_token()
            delta = event["delta"]
            if delta.get("type") == "text_delta":
                emit({"type": "delta", "kind": "content", "text": delta["text"]})
            elif delta.get("type") == "thinking_delta":
                emit({"type": "delta", "kind": "reasoning", "text": delta["thinking"]})
            elif delta.get("type") not in CLAUDE_DELTAS_IGNORED:
                raise RuntimeError(f"Claude Code streamed a {delta.get('type')} delta, which the relay does not relay: {json.dumps(event)[:500]}")
        elif kind == "message_delta":
            self.raw_usage.update(event.get("usage") or {})
            details = self.raw_usage.get("output_tokens_details") or {}
            raw = self.raw_usage
            self.profiler.usage(
                messages_usage(raw.get("input_tokens", 0), raw.get("output_tokens", 0), raw.get("cache_read_input_tokens") or 0, raw.get("cache_creation_input_tokens") or 0, details.get("thinking_tokens"))
            )
        elif kind == "message_stop":
            self.profiler.model_end()
            self.calling = False

    def tool_result(self, block: dict[str, Any]) -> None:
        call = self.calls[block["tool_use_id"]]
        failed = bool(block.get("is_error"))
        emit({"type": "tool", "id": call["id"], "name": call["name"], "arguments": call["input"], "output": _claude_output(block.get("content")), "is_error": failed})
        self.profiler.tool_end(call["id"], is_error=failed)
        if not self.profiler.tools_running:
            self.asked = time.perf_counter()


def _claude_output(content: str | list[dict[str, Any]] | None) -> str:
    """A tool result's content: its text parts as they are, any other part (an image) as its JSON."""
    return content if isinstance(content, str) else "".join(part["text"] if part.get("type") == "text" else json.dumps(part) for part in content or [])


def jsonl(text: str) -> list[str]:
    """A harness's record's lines, which end at "\n" alone: str.splitlines also ends one at a character that JSON
    may hold as it is (U+0085, U+2028), such as one in a tool's output."""
    return text.removesuffix("\n").split("\n")


def claude_subagent(record: Path, subagent: str, started_by: str, finished: float | None) -> None:
    """Relay a subagent's steps from its own session record (subagents/agent-<id>.jsonl), each at its
    record's time, then its end, when it finished (``finished``), with its final message. Its messages
    come whole, a block per record: a new message id is its next model call. A forked subagent's record
    starts with the context it was forked with (after a fork-context-ref): copies of the parent's
    records up to the result of the call that started it (``started_by``), which holds its task."""
    calls: dict[str, dict[str, Any]] = {}
    message_id, final, copied = None, "", False
    for line in jsonl(record.read_text(encoding="utf-8")):
        entry = json.loads(line)
        if entry["type"] == "fork-context-ref":
            copied = True
        if copied:
            content = entry["message"]["content"] if entry["type"] == "user" else None
            copied = not (isinstance(content, list) and any(block.get("type") == "tool_result" and block["tool_use_id"] == started_by for block in content))
            continue
        if entry["type"] not in {"assistant", "user"}:
            continue
        at = datetime.fromisoformat(entry["timestamp"].replace("Z", "+00:00")).timestamp()
        message = entry["message"]
        if entry["type"] == "assistant":
            if message["id"] != message_id:
                message_id, final = message["id"], ""
                emit({"type": "call", "parent": subagent, "at": at})
            for block in message["content"]:
                if block["type"] in {"thinking", "text"}:
                    emit({"type": "delta", "kind": "reasoning" if block["type"] == "thinking" else "content", "text": block[block["type"]], "parent": subagent, "at": at})
                    final += block["text"] if block["type"] == "text" else ""
                elif block["type"] == "tool_use":
                    calls[block["id"]] = block
                    emit({"type": "tool_start", "id": block["id"], "name": block["name"], "parent": subagent, "at": at})
        elif isinstance(message["content"], list):
            for block in message["content"]:
                if block.get("type") == "tool_result":
                    call = calls[block["tool_use_id"]]
                    emit({"type": "tool", "id": call["id"], "name": call["name"], "arguments": call["input"], "output": _claude_output(block.get("content")), "is_error": bool(block.get("is_error")), "parent": subagent, "at": at})
    if copied:
        raise RuntimeError(f"Claude Code's record of subagent {subagent} holds only the context it was forked with")
    if finished is not None:
        emit({"type": "subagent_end", "id": subagent, "output": final, "at": finished})


def _claude_usage(models: dict[str, Any]) -> dict[str, int]:
    total: dict[str, int] = {}
    for counts in models.values():
        accumulate_usage(
            total,
            messages_usage(counts["inputTokens"], counts["outputTokens"], counts["cacheReadInputTokens"], counts["cacheCreationInputTokens"], counts.get("thinkingTokens")),
        )
    return total


def _ms(result: dict[str, Any], name: str) -> float | None:
    value = result.get(name)
    return value / 1000 if isinstance(value, (int, float)) and not isinstance(value, bool) else None


def run_claude(workspace: Path, prompt: str, options: dict[str, Any]) -> dict[str, Any]:
    # OpenRouter's Anthropic-compatible API is its API root without /v1, to which Claude Code adds /v1/messages.
    base_url, key = required(options, "base_url"), required(options, "api_key_env")
    if not base_url.rstrip("/").endswith("/v1"):
        raise ValueError("Claude Code needs option base_url, OpenRouter's API root ending in /v1")
    command = [str(NPM / ".bin/claude"), "-p", "--output-format", "stream-json", "--verbose", "--include-partial-messages", "--permission-mode", "bypassPermissions", "--model", required(options, "model")]
    # --system-prompt replaces Claude Code's own system prompt.
    command += ["--system-prompt", required(options, "system_prompt")]
    # Every agent runs as a single loop: no tool that starts or talks to another agent.
    # And no web search, whose results change by the day.
    command += ["--disallowedTools", "Agent", "Workflow", "ListAgents", "SendMessage", "WebSearch"]
    # A variant's MCP servers, and no other (no user, project or plugin server).
    servers = mcp_servers(options)
    if servers:
        command += ["--mcp-config", json.dumps({"mcpServers": {name: {"type": "stdio", **server, "timeout": int(required(options, "tool_timeout")) * 1000} for name, server in servers.items()}}), "--strict-mcp-config"]
    relay = ClaudeRelay()
    window = required(options, "context_window")
    env = {
        "ANTHROPIC_BASE_URL": base_url.rstrip("/").removesuffix("/v1"), "ANTHROPIC_AUTH_TOKEN": os.environ[key], "ANTHROPIC_API_KEY": "",
        # The model's context window, which Claude Code cannot know for a model not its own.
        "CLAUDE_CODE_MAX_CONTEXT_TOKENS": window, "CLAUDE_CODE_AUTO_COMPACT_WINDOW": window,
    }
    emit({"type": "prompt", "text": prompt})
    raw = Path(required(options, "raw"))
    status, diagnostics = stream_child(command, cwd=workspace, input_text=prompt, on_event=relay, env=env, tee=raw / "stdout")
    result = relay.result
    if result is None:
        raise HarnessFailure(diagnostics or f"Claude Code exited with status {status} and no result", relay.version)
    if any(relay.mcp.get(name) != "connected" for name in servers):
        raise HarnessFailure(f"Claude Code did not connect every MCP server: {relay.mcp}", relay.version)
    # Claude Code's own session record: ~/.claude/projects/<cwd>/<session>.jsonl, with its subagents'
    # (<session>/subagents/agent-<id>.jsonl).
    keep(Path.home() / ".claude" / "projects", raw)
    for call, subagent in relay.subagents.items():
        records = list((raw / "projects").glob(f"*/{relay.session}/subagents/agent-{subagent}.jsonl"))
        if len(records) != 1:
            raise HarnessFailure(f"Claude Code recorded {len(records)} session records for subagent {subagent}", relay.version)
        claude_subagent(records[0], subagent, call, relay.finished.get(subagent))
    if not relay.version:
        raise RuntimeError("Claude Code's init event reports no claude_code_version")
    if relay.version != npm_version("claude"):
        raise RuntimeError(f"Claude Code {relay.version} ran, not the installed {npm_version('claude')}")
    failed = bool(result.get("is_error")) or status != 0
    if relay.calling:
        # A call whose stream never finished (the provider failed every request): a failed attempt, no model call.
        relay.profiler.model_end(error=f"{result.get('result')}".strip() or "the model call did not complete")
    emit_step(relay.profiler.close())
    profile = relay.profiler.finish(_claude_usage(result["modelUsage"]))
    # Claude Code's own clock and cost: the whole run, its time on the model's API, its first token.
    reported = {
        "duration_s": _ms(result, "duration_ms"),
        "model_s": _ms(result, "duration_api_ms"),
        "ttft_s": _ms(result, "ttft_ms"),
        "cost": result.get("total_cost_usd"),
        "turns": result.get("num_turns"),
        "usage_by_model": {model: _claude_usage({model: counts}) for model, counts in result["modelUsage"].items()},
    }
    error = f"{result.get('result')} {diagnostics}".strip() if failed else None
    return done(relay.version, result.get("result", ""), profile, error, reported)


# ---------------------------------------------------------------------------------------------------
# codex: the Codex CLI (codex exec --json), the release harnesses-npm/ installs, with a CODEX_HOME of its own.
#
# Its errors are relayed as they arrive. The run's profile and its trace are built afterwards from the
# session Codex records (its rollout), on Codex's own clock: a model call runs from the turn's start, or
# from the last output of the tools it asked for, to Codex's record of the response, with the usage
# Codex counted for it. The rollout holds what `exec --json` leaves out: the model's reasoning (its
# events carry none, even with show_raw_agent_reasoning), the tools by the names the model called them
# (exec_command, update_plan with the agent's plan, apply_patch), their exit codes, and compactions.
# The turns Codex injects (its developer messages, its environment context) run.py reads from its requests.

EXIT = re.compile(r"Process exited with code (-?\d+)")
# tool_search_call: Codex's search of the tools it defers, which are a variant's MCP tools (Codex 0.167.0 always defers
# them: `codex features list` shows tool_search_always_defer_mcp_tools removed, always on, and no setting turns it off), relayed
# as the call of a tool named tool_search, its output the tools it found. No provided harness's run defers a tool.
TOOL_CALLS = {"function_call", "custom_tool_call", "local_shell_call", "tool_search_call"}
TOOL_OUTPUTS = {"function_call_output", "custom_tool_call_output", "tool_search_output"}  # ResponseItem has no output kind of a local shell call's own
# Every kind of event Codex 0.167.0 prints with `exec --json` and every kind of item they carry: ThreadEvent and
# ThreadItemDetails in codex-rs/exec/src/exec_events.rs at tag rust-v0.167.0. On an upgrade, list them again.
CODEX_EVENTS = {"thread.started", "turn.started", "turn.completed", "turn.failed", "item.started", "item.updated", "item.completed", "error"}
CODEX_ITEMS = {"agent_message", "reasoning", "command_execution", "file_change", "mcp_tool_call", "collab_tool_call", "web_search", "todo_list", "error"}
# Every kind of record its session (rollout) holds, by the record's type and, for an event_msg or a response_item,
# its payload's: RolloutItemWire in codex-rs/history/src/rollout_payload.rs, of which codex-rs/rollout/src/policy.rs
# (persisted_rollout_item) keeps, of the response items, all but compaction_trigger and other, and of the events
# those of a paginated history, its runs' (a legacy history's events, user_message and the others, fail the run).
# The trace relays the kinds codex_session handles; these carry nothing it needs, each for its reason.
CODEX_RECORDS_IGNORED = {
    ("turn_context", None): "the turn's settings (model, folder, policies), which its requests carry",
    ("world_state", None): "a snapshot of its environment, which its requests carry",
    ("dynamic_tools_updated", None): "the tools it offers, which its requests carry, read by run.py",
    ("inter_agent_communication", None): "a message between agents, which multi_agent off sends none of",
    ("inter_agent_communication_metadata", None): "a message between agents, which multi_agent off sends none of",
    ("retained_context", None): "the context a compaction keeps, which the requests after it carry",
    ("security_risk_score", None): "a risk score of its own for the session",
    ("realtime_item", None): "an item of a realtime voice conversation, which exec holds none of",
    ("event_msg", "thread_goal_updated"): "the thread's goal, which exec sets none of",
    ("event_msg", "thread_rolled_back"): "a history rolled back; the requests after it carry the history left",
    ("response_item", "additional_tools"): "tools added to its requests, which carry them, read by run.py",
    ("response_item", "configuration_update"): "a reasoning setting for the requests after it, which carry it",
    # Every compaction goes through Session::replace_compacted_history (codex-rs/core/src/compact.rs), whose
    # compacted record the trace relays; these are the encrypted summaries in the history it replaced.
    ("response_item", "compaction"): "a compaction's encrypted summary; its compacted record is relayed",
    ("response_item", "context_compaction"): "a compaction's encrypted summary; its compacted record is relayed",
    # Codex's view of a turn's items (TurnItem, codex-rs/protocol/src/items.rs), which mirrors the response
    # items the trace relays: of these it reads only a command's output and exit code, and a spawned agent.
    **{("item_completed", item): "the item view of a response item the trace relays" for item in (
        "UserMessage", "FunctionCallOutput", "HookPrompt", "AgentMessage", "Plan", "Reasoning", "DynamicToolCall", "SubAgentActivity",
        "WebSearch", "ImageView", "Extension", "ImageGeneration", "EnteredReviewMode", "ExitedReviewMode", "FileChange", "McpToolCall", "ContextCompaction",
    )},
}
# The kinds codex_session reads. A message of another role than the assistant's is the prompt or a turn Codex
# injected, which run.py reads from its requests; thread_settings_applied marks where a forked thread's own records start.
CODEX_RECORDS = {
    ("session_meta", None), ("compacted", None), ("token_usage_record", None), ("item_completed", "CommandExecution"), ("item_completed", "CollabAgentToolCall"),
    *(("event_msg", kind) for kind in ("task_started", "task_complete", "token_count", "thread_settings_applied", "turn_aborted")),
    *(("response_item", kind) for kind in ("message", "reasoning", *TOOL_CALLS, *TOOL_OUTPUTS)),
}
# The kinds that would leave out of the trace what it must hold, which fail the run.
CODEX_RECORDS_REFUSED = {
    ("response_item", "agent_message"): "a message to or from another agent, which multi_agent off should send none of",
    ("response_item", "web_search_call"): "a hosted web search, which the relay does not relay",
    ("response_item", "image_generation_call"): "a hosted image generation, which the relay does not relay",
    **{("event_msg", kind): "of a legacy history, which the trace does not read" for kind in (
        "user_message", "agent_message", "agent_reasoning", "agent_reasoning_raw_content", "entered_review_mode", "exited_review_mode",
        "patch_apply_end", "context_compacted", "mcp_tool_call_end", "web_search_end", "image_generation_end", "sub_agent_activity",
    )},
}


class CodexRelay:
    def __init__(self) -> None:
        self.thread: str | None = None
        self.answer = ""
        self.usage: dict[str, int] | None = None
        self.failure: str | None = None
        # When the turn failed, on the session's clock: Codex retries a failed request inside the turn
        # (the waiting is model time) and emits nothing for the request itself.
        self.failed_at: float | None = None

    def __call__(self, event: dict[str, Any]) -> None:
        kind = event.get("type")
        if kind not in CODEX_EVENTS or (kind.startswith("item.") and event["item"]["type"] not in CODEX_ITEMS):
            raise RuntimeError(f"Codex printed an event of a kind the relay does not know: {json.dumps(event)[:500]}")
        # The rest carry nothing it needs: turn.started (the trace times turns from the rollout), an item started or
        # updated (its completion is), and a completed item but a message or an error (the rollout records it, and
        # the trace is built from the rollout).
        if kind == "thread.started":
            self.thread = event["thread_id"]
        elif kind == "turn.completed":
            self.usage = event["usage"]
        elif kind == "turn.failed":
            self.failure = json.dumps(event.get("error") or event.get("message"))
            self.failed_at = datetime.now().timestamp()
            emit({"type": "note", "kind": "error", "text": self.failure})
        elif kind == "error":
            # A stream Codex reconnects ("Reconnecting... 2/5 ...") is a request it sends again.
            message = event.get("message", "")
            emit({"type": "note", "kind": "retry" if message.startswith("Reconnecting") else "error", "text": message})
        elif kind == "item.completed" and event["item"]["type"] == "error":
            emit({"type": "note", "kind": "error", "text": event["item"]["message"]})
        elif kind == "item.completed" and event["item"]["type"] == "agent_message":
            self.answer = event["item"]["text"]


def _tool_failed(payload: dict[str, Any]) -> bool:
    """Whether a tool's output says its process failed, as Codex's tools report an exit."""
    output = payload.get("output")
    if isinstance(output, str):
        if found := EXIT.search(output):
            return int(found.group(1)) != 0
        try:
            output = json.loads(output)
        except json.JSONDecodeError:
            return False
    code = output.get("metadata", {}).get("exit_code") if isinstance(output, dict) else None
    return code not in (None, 0)


def _codex_usage(counts: dict[str, int]) -> dict[str, int]:
    """One call's usage from Codex's counts, whose input holds the cached tokens."""
    return {
        "prompt_tokens": counts["input_tokens"],
        "completion_tokens": counts["output_tokens"],
        "total_tokens": counts["input_tokens"] + counts["output_tokens"],
        "cached_tokens": counts.get("cached_input_tokens", 0),
        "cache_write_tokens": counts.get("cache_write_input_tokens", 0),
        "reasoning_tokens": counts.get("reasoning_output_tokens", 0),
    }


def _codex_arguments(payload: dict[str, Any]) -> Any:
    """What a tool call of Codex's asked: a function's JSON arguments, a custom tool's input text (an
    apply_patch patch), a tool search's query, a local shell call's action."""
    if payload["type"] == "function_call":
        return json.loads(payload["arguments"])
    if payload["type"] == "tool_search_call":
        return payload["arguments"]
    return payload["input"] if payload["type"] == "custom_tool_call" else payload["action"]


def codex_session(session: Path, started: float, total: dict[str, int] | None, failed_at: float | None, subagent: str | None = None) -> tuple[RunProfile, dict[str, Any], list[tuple[str, str, str]]]:
    """The run's profile from Codex's session record, what Codex reported of itself, and the subagents it
    spawned (each its id, its thread's; the id of the spawn_agent call; its task); its trace is relayed, each
    event at its record's time, as ``subagent``'s when the record is that subagent's thread's, and then
    that subagent's end, at its last finished turn, with that turn's last message.

    Codex records a call's usage (token_count) after the outputs of the tools it asked for, so the next
    call is opened only when its response appears, from when it was asked for: the turn's start, the
    last tool's output, or the previous response. A turn that failed (``failed_at``) ends in a request
    that got no response, from when it was asked for to the failure, retries included."""
    now = started
    profiler = StreamProfiler(clock=lambda: now)
    calling, asked, reported = False, started, {}
    calls: dict[str, dict[str, Any]] = {}
    spawned: list[tuple[str, str, str]] = []
    finished: tuple[float, str] | None = None
    thread, copied = None, False
    nested = {} if subagent is None else {"parent": subagent}

    def relay(event: dict[str, Any]) -> None:
        emit(event | nested)

    # Each command Codex ran, by its call id: its output and exit code as Codex reports them.
    commands = {}
    for line in jsonl(session.read_text(encoding="utf-8")):
        payload = json.loads(line).get("payload") or {}
        if payload.get("type") == "item_completed" and payload["item"]["type"] == "CommandExecution":
            commands[payload["item"]["id"]] = payload["item"]
    for line in jsonl(session.read_text(encoding="utf-8")):
        record = json.loads(line)
        payload = record.get("payload") or {}
        kind = payload.get("type") if record["type"] in {"event_msg", "response_item"} else record["type"]
        key = ("item_completed", payload["item"]["type"]) if kind == "item_completed" else (record["type"], payload["type"] if kind != record["type"] else None)
        if key in CODEX_RECORDS_REFUSED:
            raise RuntimeError(f"Codex's session holds a {key[1] or key[0]} record, {CODEX_RECORDS_REFUSED[key]}: {line[:500]}")
        if key not in CODEX_RECORDS and key not in CODEX_RECORDS_IGNORED:
            raise RuntimeError(f"Codex's session holds a record of a kind the relay does not know: {line[:500]}")
        # A forked subagent's record holds the history it was forked with, another thread's (from that
        # thread's session_meta), until the thread's own settings start its own records.
        if kind == "session_meta":
            thread = thread or payload["id"]
            copied = payload["id"] != thread
            continue
        if copied:
            copied = not (kind == "thread_settings_applied" and payload["thread_id"] == thread)
            continue
        now = datetime.fromisoformat(record["timestamp"].replace("Z", "+00:00")).timestamp()
        responding = kind in TOOL_CALLS or kind == "reasoning" or (kind == "message" and payload.get("role") == "assistant")
        if (responding or kind == "token_usage_record") and not calling and not profiler.tools_running:
            now, at = asked, now
            profiler.model_start()
            now, calling = at, True
            relay({"type": "call", "at": now})
        if kind == "task_started":
            asked = now
        elif kind == "reasoning":
            # Its raw text when the provider sent it, else its summary.
            text = "".join(part["text"] for part in payload.get("content") or payload["summary"])
            relay({"type": "delta", "kind": "reasoning", "text": text, "at": now})
        elif kind == "message" and payload.get("role") == "assistant":
            relay({"type": "delta", "kind": "content", "text": "".join(part["text"] for part in payload["content"]), "at": now})
        elif kind == "turn_aborted":
            relay({"type": "note", "kind": "error", "text": f"Codex aborted the turn: {json.dumps(payload)}", "at": now})
        elif kind == "compacted":
            # Its fields but the history it replaced the context with (the requests after it carry that).
            facts = {name: value for name, value in payload.items() if not name.startswith("replacement_history")}
            relay({"type": "note", "kind": "compaction", "text": json.dumps(facts), "at": now})
        elif kind in TOOL_CALLS:
            if calling:
                profiler.model_end()
            calls[payload["call_id"]] = payload
            name = payload.get("name") or ("tool_search" if kind == "tool_search_call" else kind)
            profiler.tool_start(payload["call_id"], name)
            relay({"type": "tool_start", "id": payload["call_id"], "name": name, "at": now})
        elif kind == "token_usage_record" and calling:
            profiler.model_end()
            calling, asked = False, now
        elif kind == "token_count" and payload.get("info"):
            profiler.usage(_codex_usage(payload["info"]["last_token_usage"]))
        elif kind in TOOL_OUTPUTS:
            failed = _tool_failed(payload)
            profiler.tool_end(payload["call_id"], is_error=failed)
            call, output = calls[payload["call_id"]], payload["tools"] if kind == "tool_search_output" else payload["output"]
            output = output if isinstance(output, str) else json.dumps(output)
            exit_code = {"exit_code": int(found.group(1))} if (found := EXIT.search(output)) else {}
            if payload["call_id"] in commands:
                command = commands[payload["call_id"]]
                output, exit_code = command["aggregated_output"], {"exit_code": command["exit_code"]}
            name = call.get("name") or ("tool_search" if call["type"] == "tool_search_call" else call["type"])
            relay({"type": "tool", "id": payload["call_id"], "name": name, "arguments": _codex_arguments(call), "output": output, "is_error": failed, **exit_code, "at": now})
            if not profiler.tools_running:
                asked = now
        elif kind == "task_complete":
            ttft = payload.get("time_to_first_token_ms")
            reported = {"duration_s": payload["duration_ms"] / 1000, "ttft_s": None if ttft is None else ttft / 1000}
            finished = now, payload["last_agent_message"] or ""
        elif kind == "item_completed" and payload["item"]["type"] == "CollabAgentToolCall" and payload["item"]["tool"] == "spawn_agent":
            spawned += [(child, payload["item"]["id"], payload["item"]["prompt"]) for child in payload["item"]["receiver_thread_ids"]]
    if failed_at is not None and not profiler.tools_running:
        if not calling:
            now = asked
            profiler.model_start()
        now = max(failed_at, now)
        profiler.model_end(error="the request failed")
    if copied:
        raise RuntimeError(f"Codex's record of thread {thread} holds only the history it was forked with")
    if subagent is not None and finished is not None:
        emit({"type": "subagent_end", "id": subagent, "output": finished[1], "at": finished[0]})
    # The rollout holds no streamed tokens, so the profile has no first token of its own.
    return profiler.finish(None if total is None else _codex_usage(total)), reported, spawned


def codex_rollout(raw: Path, thread: str) -> Path:
    """The rollout of Codex's thread ``thread``, kept in ``raw``."""
    rollouts = list(raw.glob(f"rollout-*{thread}.jsonl"))
    if len(rollouts) != 1:
        raise RuntimeError(f"Codex recorded {len(rollouts)} sessions for thread {thread}")
    return rollouts[0]


def run_codex(workspace: Path, prompt: str, options: dict[str, Any]) -> dict[str, Any]:
    provider = required(options, "provider")
    version = npm_version("codex")
    base_url, key = json.dumps(required(options, "base_url")), json.dumps(required(options, "api_key_env"))
    sandbox = required(options, "sandbox")
    table = f'{{name={json.dumps(provider)},base_url={base_url},env_key={key},wire_api="responses"}}'
    command = [
        str(NPM / ".bin/codex"), "exec", "--json", "--color", "never", "--skip-git-repo-check", "--sandbox", sandbox, "--cd", str(workspace),
        # Codex's plugin sync clones a repo into CODEX_HOME from a background git that outlives Codex; the run needs no plugins.
        "--disable", "plugins",
        # Every agent runs as a single loop: no subagents.
        "--disable", "multi_agent",
        # No web search, whose results change by the day.
        "-c", 'web_search="disabled"',
        "--model", required(options, "model"),
        "-c", f"model_provider={json.dumps(provider)}", "-c", f"model_providers.{provider}={table}",
        # The model's reasoning text as it streams it, not only its summaries.
        "-c", "show_raw_agent_reasoning=true",
        # Its shell commands run in a non-login shell: a login zsh runs macOS's /etc/zprofile, whose path_helper
        # puts /usr/bin ahead of the task's environment on PATH.
        "-c", "allow_login_shell=false",
    ]
    # A variant's MCP servers, each required: Codex fails when one does not start.
    for name, server in mcp_servers(options).items():
        command += ["-c", f"mcp_servers.{name}.command={json.dumps(server['command'])}", "-c", f"mcp_servers.{name}.args={json.dumps(server['args'])}", "-c", f"mcp_servers.{name}.required=true", "-c", f"mcp_servers.{name}.tool_timeout_sec={required(options, 'tool_timeout')}"]
    relay = CodexRelay()
    try:
        with tempfile.TemporaryDirectory(prefix="codex-") as home:
            # model_instructions_file replaces Codex's own base instructions.
            instructions = Path(home, "instructions.md")
            instructions.write_text(required(options, "system_prompt"), encoding="utf-8")
            catalog = Path(home, "model_catalog.json")
            catalog.write_text(json.dumps(codex_catalog(command, required(options, "model"), int(required(options, "context_window")), input_modalities(options))), encoding="utf-8")
            command += ["-c", f"model_instructions_file={json.dumps(str(instructions))}", "-c", f"model_catalog_json={json.dumps(str(catalog))}", "-"]
            started = datetime.now().timestamp()
            emit({"type": "prompt", "text": prompt})
            raw = Path(required(options, "raw"))
            status, diagnostics = stream_child(command, cwd=workspace, input_text=prompt, on_event=relay, env={"CODEX_HOME": home}, tee=raw / "stdout")
            if relay.thread is None:
                raise RuntimeError(diagnostics or f"Codex exited with status {status} and started no thread")
            # Codex's session records: the run's thread's rollout, and each subagent's thread's.
            for rollout in Path(home, "sessions").rglob("rollout-*.jsonl"):
                keep(rollout, raw)
            profile, reported, spawned = codex_session(codex_rollout(raw, relay.thread), started, relay.usage, relay.failed_at)
            # Each subagent, started when its thread's record begins; the agent that spawned it, None for the run's.
            subagents = [(*item, None) for item in spawned]
            for subagent, call, task, parent in subagents:
                rollout = codex_rollout(raw, subagent)
                begun = datetime.fromisoformat(json.loads(rollout.open(encoding="utf-8").readline())["timestamp"].replace("Z", "+00:00")).timestamp()
                emit({"type": "subagent_start", "id": subagent, "tool_call_id": call, "task": task, "at": begun, **({} if parent is None else {"parent": parent})})
                subagents += [(*item, subagent) for item in codex_session(rollout, begun, None, None, subagent)[2]]
    except RuntimeError as error:
        raise HarnessFailure(str(error), version) from error
    failed = status != 0 or relay.failure is not None or relay.usage is None
    return done(version, relay.answer, profile, f"Codex failed with status {status}: {relay.failure or diagnostics}" if failed else None, reported)


# ---------------------------------------------------------------------------------------------------
# hermes: Hermes Agent's one-shot run, in this process, as `hermes -z` runs it.
#
# Every request to the model is timed around Hermes's own request methods, with the usage Hermes
# reads from its response, and every tool through Hermes's tool callbacks, failed when Hermes itself
# would call it failed. The run's tokens are Hermes's own account of them. A subagent (delegate_task's
# child agent, run in this process) is relayed as its own, from its run's start to its final response,
# its requests and tools through the same methods and callbacks, and is not profiled.


# Hermes reports what it does through the callbacks its agent takes: every *_callback parameter of AIAgent.__init__
# in hermes-agent 0.19.0's run_agent.py (a run fails if the installed AIAgent takes another set; on an upgrade, list
# them again). The relay sets tool_start, tool_complete and status (HermesRelay.status, whose kinds are those
# run_agent.py and agent/conversation_compression.py call it with); the others carry nothing it needs.
HERMES_CALLBACKS = {
    "tool_start_callback": None,
    "tool_complete_callback": None,
    "status_callback": None,
    "tool_progress_callback": "a running tool's progress line; its whole result comes to tool_complete",
    "thinking_callback": "a spinner's thinking line; the reasoning comes whole in the response the relay reads",
    "reasoning_callback": "the reasoning as it streams; it comes whole in the response the relay reads",
    "stream_delta_callback": "the reply as it streams (`hermes -z` sets none); it comes whole in the response",
    "interim_assistant_callback": "the text of a reply that also calls tools; it comes whole in the response",
    "tool_gen_callback": "a tool call starting to stream (`hermes -z` sets none); the call comes whole in the response",
    "step_callback": "an iteration of its loop; the relay times its steps from its requests",
    "clarify_callback": "the clarify tool's question, answered by `hermes -z`'s own callback; its call comes as any tool",
    "read_terminal_callback": "a read of the terminal a TUI shows, which a one-shot run has none of",
    "notice_callback": "an account's credit notice for a TUI to show",
    "notice_clear_callback": "the end of an account's credit notice",
    "event_callback": "a gateway's session event (session:compress); the relay sees a compaction in the next request",
    "reaction_callback": "an emoji reaction for a chat gateway",
}
# What Hermes's status lines say: a step of its retry or compaction logic (lifecycle), which the relay records from
# the requests themselves, or a side path that failed (warn: an auxiliary model, a compression), which it relays.
HERMES_STATUS = {"lifecycle", "warn"}


class HermesRelay:
    """Hermes may run tools on threads, so each event is handled whole under one lock.

    A request carrying a context summary it has not carried before follows a compaction (the summary
    itself is a turn Hermes injected, which run.py reads from the request as sent)."""

    def __init__(self, out: TextIO) -> None:
        self.out = out
        self.profiler = StreamProfiler()
        self.lock = threading.Lock()
        self.depth = 0  # a request method may call the other: only the outer one is the request
        self.agent: Any = None
        self.summaries: set[str] = set()  # the context summaries requests have carried
        self.failed: str | None = None  # the last request's failure, when the next one retries it
        # The tool call each thread runs: a subagent is made inside its delegate_task call, which Hermes
        # never runs in parallel, so on the thread its tool_start callback was called on.
        self.running = threading.local()
        self.subagent_depth: dict[str, int] = {}  # each subagent's requests in flight
        # Once Hermes has answered, the run is over, as `hermes -z` ends there: nothing after is relayed.
        self.closed = False
        self.unknown: str | None = None  # the first status of a kind HERMES_STATUS does not hold

    def emit(self, event: dict[str, Any]) -> None:
        if not self.closed:
            self.out.write(json.dumps(event, separators=(",", ":")) + "\n")
            self.out.flush()

    def step(self, step: StepProfile | None) -> None:
        if step is not None:
            self.emit({"type": "step", "step": step.step, "cost": 0.0, "usage": step.usage, "metrics": step.to_dict()})

    def compacted(self, messages: list[dict[str, Any]], nested: dict[str, str]) -> None:
        """A compaction, when the request carries a context summary no request carried before."""
        from agent.context_compressor import ContextCompressor

        for message in messages:
            content = message.get("content")
            if ContextCompressor._is_context_summary_content(content) and json.dumps(content) not in self.summaries:
                self.summaries.add(json.dumps(content))
                self.emit({"type": "note", "kind": "compaction", "text": "Hermes compacted its context into a summary, the injected turn below", **nested})

    def request(self, agent: Any, call: Any, api_kwargs: dict[str, Any], *, on_first_delta: Any = None) -> Any:
        if (subagent := getattr(agent, "_subagent_id", None)) is not None:
            return self.subagent_request(subagent, call, api_kwargs, on_first_delta)
        with self.lock:
            closed = self.closed
            if not closed:
                self.depth += 1
            if self.depth == 1 and not closed:
                self.compacted(api_kwargs["messages"], {})
                if self.failed is not None:
                    self.emit({"type": "note", "kind": "retry", "text": f"the request is sent again after: {self.failed}"})
                    self.failed = None
                self.step(self.profiler.model_start())

        def first_delta() -> None:
            with self.lock:
                if not self.closed:
                    self.profiler.first_token()
            if on_first_delta is not None:
                on_first_delta()

        if closed:
            return call(first_delta)

        try:
            response = call(first_delta)
        except BaseException as error:
            with self.lock:
                self.depth -= 1
                if self.depth == 0 and not self.closed:
                    self.failed = str(error) or type(error).__name__
                    self.profiler.model_end(error=self.failed)
                    self.emit({"type": "note", "kind": "error", "text": self.failed})
            raise
        with self.lock:
            self.depth -= 1
            if self.depth == 0 and not self.closed:
                self.profiler.model_end(usage=self.response_usage(response))
                self.emit({"type": "call"})
                self.reply(response, {})
        return response

    def subagent_request(self, subagent: str, call: Any, api_kwargs: dict[str, Any], on_first_delta: Any) -> Any:
        nested = {"parent": subagent}
        with self.lock:
            depth = self.subagent_depth[subagent] = self.subagent_depth.get(subagent, 0) + 1
            if depth == 1:
                self.compacted(api_kwargs["messages"], nested)
        try:
            response = call(on_first_delta)
        except BaseException as error:
            with self.lock:
                self.subagent_depth[subagent] -= 1
                if depth == 1:
                    self.emit({"type": "note", "kind": "error", "text": str(error) or type(error).__name__, **nested})
            raise
        with self.lock:
            self.subagent_depth[subagent] -= 1
            if depth == 1:
                self.emit({"type": "call", **nested})
                self.reply(response, nested)
        return response

    def reply(self, response: Any, nested: dict[str, str]) -> None:
        """The response's reasoning and text, which Hermes streams to no one here, as whole deltas."""
        message = response.choices[0].message
        reasoning = getattr(message, "reasoning_content", None) or getattr(message, "reasoning", None)
        for kind, text in (("reasoning", reasoning), ("content", message.content)):
            if text:
                self.emit({"type": "delta", "kind": kind, "text": text, **nested})

    def response_usage(self, response: Any) -> dict[str, int] | None:
        from agent.usage_pricing import normalize_usage

        raw = getattr(response, "usage", None)
        if not raw:
            return None
        usage = normalize_usage(raw, provider=self.agent.provider, api_mode=self.agent.api_mode)
        return messages_usage(usage.input_tokens, usage.output_tokens, usage.cache_read_tokens, usage.cache_write_tokens, usage.reasoning_tokens)

    def tool_start(self, agent: Any, call_id: str, name: str, arguments: Any) -> None:
        self.running.call = call_id
        subagent = getattr(agent, "_subagent_id", None)
        with self.lock:
            if self.closed:
                return
            if subagent is None:
                self.profiler.tool_start(call_id, name)
            self.emit({"type": "tool_start", "id": call_id, "name": name, **({} if subagent is None else {"parent": subagent})})

    def status(self, agent: Any, kind: str, message: str) -> None:
        if kind not in HERMES_STATUS:
            # Hermes swallows what its status callback raises, so the run fails once Hermes returns.
            self.unknown = self.unknown or f"Hermes reported a status of a kind the relay does not know: {kind!r}: {message}"
        elif kind == "warn":
            subagent = getattr(agent, "_subagent_id", None)
            with self.lock:
                self.emit({"type": "note", "kind": "error", "text": message, **({} if subagent is None else {"parent": subagent})})

    def tool_complete(self, agent: Any, call_id: str, name: str, arguments: Any, result: Any) -> None:
        from agent.display import _detect_tool_failure

        failed, _ = _detect_tool_failure(name, result if isinstance(result, str) else None)
        subagent = getattr(agent, "_subagent_id", None)
        with self.lock:
            if self.closed:
                return
            if subagent is None:
                self.profiler.tool_end(call_id, is_error=failed)
            output = result if isinstance(result, str) else json.dumps(result, default=str)
            self.emit({"type": "tool", "id": call_id, "name": name, "arguments": arguments, "output": output, "is_error": failed, **({} if subagent is None else {"parent": subagent})})

    def subagent(self, agent: Any, user_message: Any, run: Callable[[], dict[str, Any]]) -> dict[str, Any]:
        """A subagent's run: its start, linked to the delegate_task call it was made in, with its task, then
        its end with its final response."""
        subagent, parent = agent._subagent_id, agent._parent_subagent_id
        with self.lock:
            self.emit({"type": "subagent_start", "id": subagent, "tool_call_id": agent.started_by, "task": user_message, **({} if parent is None else {"parent": parent})})
        result = run()
        with self.lock:
            self.emit({"type": "subagent_end", "id": subagent, "output": result.get("final_response") or ""})
        return result


# Hermes 0.19.0's execute_code binds its RPC socket in /tmp on macOS (always, to keep the path under 104
# bytes), which the sandbox hides, so every call failed with ENOENT, and has no setting for it. Its socket
# goes where Linux's goes, tempfile.gettempdir(): the run's short temp folder (TMPDIR).
HERMES_SOCKET_DIR = '    _sock_tmpdir = "/tmp" if sys.platform == "darwin" else tempfile.gettempdir()\n'


def hermes_socket_in_temp(module: Any) -> None:
    """Redefines ``module.execute_code`` (Hermes's registry calls it by name) with its socket folder the
    run's temp folder; fails if the shipped line is not there exactly once."""
    function = module.execute_code
    source = inspect.getsource(function)
    if source.count(HERMES_SOCKET_DIR) != 1:
        raise RuntimeError(f"Hermes's execute_code ({module.__file__}) no longer chooses its socket folder as 0.19.0 does")
    patched = source.replace(HERMES_SOCKET_DIR, "    _sock_tmpdir = tempfile.gettempdir()\n")
    exec(compile("\n" * (function.__code__.co_firstlineno - 1) + patched, module.__file__, "exec"), module.__dict__)


# hermes-lean: Hermes 0.19.0 as hermes runs it, leaner for one-shot tasks (README.md, "A run"):
# - toolsets a one-shot run has no use for are off, and with them their tool definitions and their sections of
#   Hermes's system prompt: memory and session_search (across sessions), clarify (no one answers), todo, tts;
# - the skill is in its system prompt (SOUL.md) from the start, so the skills toolset is off too, and with it the
#   mandatory skill_view call, skill_manage and the skill review Hermes starts after a long run;
# - a few lines on working in few turns and ending in the skill's output format, its tags included;
# - a check before it stops: when the skill's output format names one tag (`<answer>`) and the final reply
#   holds no such block, one more user turn asks for the answer again in that format (the proxy records it
#   as an injected turn); it never sees the expected answer;
# - execute_code's scripts keep the sandbox's HTTPS proxy, which Hermes strips from their environment
#   (tools/code_execution_tool.py, _scrub_child_env), so they reach the case's hosts as its shell does.
# Its release is hermes-agent's with HERMES_LEAN, changed with every change to it, so its runs start afresh.
HERMES_LEAN = "lean.2"
HERMES_LEAN_OFF = ["memory", "session_search", "clarify", "todo", "tts", "skills"]
HERMES_LEAN_PROMPT = """

Work in as few model turns as you can: request independent tool calls together, and do a whole computation in one script rather than in many small commands. When your instructions give an output format, end with a reply in exactly that format, and wrap the answer in the tags it names even though you run in a terminal."""
HERMES_LEAN_SKILL = """

# Skill: {name}

This skill is already loaded: follow it. Its folder is {folder}; any file it mentions is there.

{text}"""


HERMES_LEAN_RECHECK = "Your reply has no <{tag}> ... </{tag}> block. Give your final answer again, in the output format your instructions give, inside <{tag}> and </{tag}>."


def hermes_lean_tag(skills: Path) -> str | None:
    """The one tag the installed skills' output format sections close (e.g. answer for `</answer>`), or None."""
    tags = {tag for path in skills.glob("*/SKILL.md") for section in re.split(r"^## ", path.read_text(encoding="utf-8"), flags=re.M)
            if section.lower().startswith("output format") for tag in re.findall(r"</([A-Za-z][\w-]*)>", section)}
    return tags.pop() if len(tags) == 1 else None


def hermes_lean_prompt(skills: Path) -> str:
    """HERMES_LEAN_PROMPT and each installed skill's SKILL.md, for SOUL.md; fails if there is no skill."""
    found = sorted(skills.glob("*/SKILL.md"))
    if not found:
        raise RuntimeError(f"hermes-lean found no skill in {skills}")
    return HERMES_LEAN_PROMPT + "".join(HERMES_LEAN_SKILL.format(name=path.parent.name, folder=path.parent, text=path.read_text(encoding="utf-8").strip()) for path in found)


def run_hermes(workspace: Path, prompt: str, options: dict[str, Any], lean: bool = False) -> dict[str, Any]:
    model, provider = required(options, "model"), required(options, "provider")
    base_url, key = required(options, "base_url"), required(options, "api_key_env")
    # The profile's clock starts before Hermes loads, as other harnesses' start before they boot.
    relay = HermesRelay(sys.stdout)
    try:
        import httpx
        import requests.adapters
        import run_agent
        from gateway.session_context import declare_stateless_channel
        from hermes_cli import oneshot
        from tools import code_execution_tool
    except ImportError as error:
        raise FileNotFoundError(f"Hermes Agent is not installed: run install.sh ({error})") from None
    callbacks = {name for name in inspect.signature(run_agent.AIAgent.__init__).parameters if name.endswith("_callback")}
    if callbacks != set(HERMES_CALLBACKS):
        raise RuntimeError(f"Hermes's AIAgent takes callbacks the relay does not know: {sorted(callbacks ^ set(HERMES_CALLBACKS))}")

    tag = hermes_lean_tag(Path.home() / ".hermes" / "skills") if lean else None

    class ProfiledAgent(run_agent.AIAgent):
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            super().__init__(*args, **kwargs)
            # The run's agent is the first one made; a subagent is made inside a delegate_task call.
            if relay.agent is None:
                relay.agent = self
            self.started_by = getattr(relay.running, "call", None)
            self.tool_start_callback = lambda *call: relay.tool_start(self, *call)
            self.tool_complete_callback = lambda *call: relay.tool_complete(self, *call)
            self.status_callback = lambda kind, message: relay.status(self, kind, message)

        def run_conversation(self, user_message: Any, *args: Any, **kwargs: Any) -> dict[str, Any]:
            run = super().run_conversation
            if getattr(self, "_subagent_id", None) is None:
                result = run(user_message, *args, **kwargs)
                if tag and not result.get("failed") and not re.search(f"<{tag}>.*?</{tag}>", result.get("final_response") or "", re.S):
                    result = run(HERMES_LEAN_RECHECK.format(tag=tag), conversation_history=result["messages"])
                return result
            return relay.subagent(self, user_message, lambda: run(user_message, *args, **kwargs))

        def _interruptible_api_call(self, api_kwargs: dict) -> Any:
            return relay.request(self, lambda _first: super(ProfiledAgent, self)._interruptible_api_call(api_kwargs), api_kwargs)

        def _interruptible_streaming_api_call(self, api_kwargs: dict, *, on_first_delta: Any = None) -> Any:
            call = super()._interruptible_streaming_api_call
            return relay.request(self, lambda first: call(api_kwargs, on_first_delta=first), api_kwargs, on_first_delta=on_first_delta)

    # Hermes works in the workspace: its shell and file tools start from TERMINAL_CWD. As `hermes -z`
    # sets itself up: no one approves anything, and nothing runs in the background.
    os.chdir(workspace)
    # Hermes takes no system prompt of a caller's: its identity is SOUL.md in its home (~/.hermes, the
    # sandbox's private home), which replaces only its identity line, the rest of its prompt kept.
    soul = Path.home() / ".hermes" / "SOUL.md"
    soul.parent.mkdir(parents=True, exist_ok=True)
    soul.write_text(required(options, "system_prompt") + (hermes_lean_prompt(soul.parent / "skills") if lean else ""), encoding="utf-8")
    # The model's context window and whether it takes images, Hermes's explicit overrides of its own lookups
    # (model.context_length, model.supports_vision). A single agent loop: Hermes's delegation toolset
    # (delegate_task) is suppressed (agent.disabled_toolsets).
    vision = "true" if "image" in input_modalities(options) else "false"
    # Hermes's shell commands source the environment of one login bash it starts first, whose /etc/profile
    # (macOS's path_helper) puts /usr/bin ahead of the task's environment on PATH: the file it sources in
    # that shell before taking the environment (terminal.shell_init_files) gives PATH back as Hermes got it.
    path = soul.parent / "path.sh"
    path.write_text(f"export PATH={shlex.quote(os.environ['PATH'])}\n", encoding="utf-8")
    servers = {name: {**server, "timeout": int(required(options, "tool_timeout"))} for name, server in mcp_servers(options).items()}
    (soul.parent / "config.yaml").write_text(
        f"model:\n  context_length: {int(required(options, 'context_window'))}\n  supports_vision: {vision}\nagent:\n  disabled_toolsets: [{', '.join(['delegation', *(HERMES_LEAN_OFF if lean else [])])}]\n"
        f"terminal:\n  shell_init_files: [{json.dumps(str(path))}]\n"
        + ("  env_passthrough: [HTTPS_PROXY, https_proxy, NO_PROXY, no_proxy]\nskills:\n  creation_nudge_interval: 0\n" if lean else "")
        # A variant's MCP servers (tools/mcp_tool.py reads mcp_servers; JSON is YAML).
        + (f"mcp_servers: {json.dumps(servers)}\n" if servers else ""),
        encoding="utf-8",
    )
    # Hermes treats a route as OpenRouter's only at OpenRouter's own address (at a local one it probes
    # for Ollama and LM Studio), so it keeps that address, and its HTTP to it (its model calls, through
    # the OpenAI client's httpx) goes to base_url, the run's proxy.
    route = httpx.URL(base_url)
    sync_send, async_send = httpx.HTTPTransport.handle_request, httpx.AsyncHTTPTransport.handle_async_request

    def proxied(request: httpx.Request) -> httpx.Request:
        if request.url.host == OPENROUTER_HOST:
            request.url = request.url.copy_with(scheme=route.scheme, host=route.host, port=route.port)
        return request

    httpx.HTTPTransport.handle_request = lambda transport, request: sync_send(transport, proxied(request))
    httpx.AsyncHTTPTransport.handle_async_request = lambda transport, request: async_send(transport, proxied(request))
    # Its model metadata (OpenRouter's model list, which sets its context window) it fetches with requests: to base_url too.
    requests_send, openrouter = requests.adapters.HTTPAdapter.send, f"https://{OPENROUTER_HOST}/"
    root = f"{route.scheme}://{route.host}:{route.port}/"

    def requests_proxied(adapter: Any, request: Any, **kwargs: Any) -> Any:
        if request.url.startswith(openrouter):
            request.url = root + request.url.removeprefix(openrouter)
        return requests_send(adapter, request, **kwargs)

    requests.adapters.HTTPAdapter.send = requests_proxied
    # Both would send OpenRouter's address to the sandbox's HTTPS_PROXY (plugins.egress), which refuses the
    # proxy's 127.0.0.1, so that address goes direct, where it is rewritten to base_url.
    os.environ.update(NO_PROXY=f"{os.environ['NO_PROXY']},{OPENROUTER_HOST}", no_proxy=f"{os.environ['no_proxy']},{OPENROUTER_HOST}")
    os.environ.update(TERMINAL_CWD=str(workspace), HERMES_YOLO_MODE="1", HERMES_ACCEPT_HOOKS="1", OPENROUTER_BASE_URL=f"https://{OPENROUTER_HOST}{route.path}", OPENROUTER_API_KEY=os.environ[key])
    hermes_socket_in_temp(code_execution_tool)
    if servers:
        # As `hermes` starts them before its first turn (hermes_cli/main.py), which _run_agent does not.
        from tools.mcp_tool import discover_mcp_tools, get_mcp_status

        discover_mcp_tools()
        if failed := [server for server in get_mcp_status() if server["status"] != "connected"]:
            raise RuntimeError(f"Hermes did not connect every MCP server: {failed}")
    declare_stateless_channel()
    logging.disable(logging.CRITICAL)
    shipped, run_agent.AIAgent = run_agent.AIAgent, ProfiledAgent
    relay.emit({"type": "prompt", "text": prompt})
    try:
        # Hermes prints as it works; the runner protocol owns stdout, so its prints are kept in raw/.
        raw = Path(required(options, "raw"))
        with (raw / "stdout").open("w", encoding="utf-8") as out, (raw / "stderr").open("w", encoding="utf-8") as err, redirect_stdout(out), redirect_stderr(err):
            answer, result = oneshot._run_agent(prompt, model=model, provider=provider, toolsets=None, use_config_toolsets=True)
    finally:
        run_agent.AIAgent = shipped
    if relay.unknown:
        raise RuntimeError(relay.unknown)
    # `hermes -z` prints its answer and exits here, ending the skill review Hermes starts in the background
    # after a long run (its result is never used): nothing after this point is relayed (main exits as it does).
    with relay.lock:
        if relay.depth:
            # A request of the review still in flight, which ends unanswered with the run: a failed attempt.
            relay.profiler.model_end(error="the run ended before its response, as `hermes -z` does")
        relay.step(relay.profiler.close())
        relay.closed = True
    # Hermes's own records: the messages it returned, and its session store (state.db, its WAL with it).
    (raw / "hermes.messages.json").write_text(json.dumps(result["messages"], indent=2, default=str), encoding="utf-8")
    for store in (Path.home() / ".hermes").glob("state.db*"):
        keep(store, raw)
    total = messages_usage(
        result.get("input_tokens") or 0, result.get("output_tokens") or 0, result.get("cache_read_tokens") or 0, result.get("cache_write_tokens") or 0, result.get("reasoning_tokens")
    )
    failed = bool(result.get("failed")) or not answer.strip()
    reported = {"cost": result.get("estimated_cost_usd"), "cost_status": result.get("cost_status"), "api_calls": result.get("api_calls")}
    error = (result.get("error") or "Hermes produced no answer") if failed else None
    return done(installed_version("hermes-agent") + (f"+{HERMES_LEAN}" if lean else ""), answer, relay.profiler.finish(total), error, reported)


def run_hermes_lean(workspace: Path, prompt: str, options: dict[str, Any]) -> dict[str, Any]:
    return run_hermes(workspace, prompt, options, lean=True)


# ---------------------------------------------------------------------------------------------------
# dsh: DeepSeek Harness in headless mode (--json), the release harnesses-npm/ installs, with a DSH_HOME of its own.
#
# Its events are profiled as they arrive. Its session-titling side call is off, so the steps' tokens
# are all the run's. dsh's events leave out a pi-ai route's reasoning tokens, so a preload on the dsh
# process records each streamed response's own usage, and a step's reasoning tokens are the provider's
# number for that step's request (DshRelay._reasoning finds it among its subagents'). Its trace comes
# afterwards from its session records (dsh_trace), the run's and each subagent's, a session of its own:
# its events cap every string at 8 KB, with no option to lift the cap (the headless projection is made
# with no options), and leave out its retried attempts, compactions and subagents. The turns dsh injects (its runtime
# context, its system reminders) run.py reads from its requests as sent.

# Loaded into the dsh process with NODE_OPTIONS: passes every event stream through unchanged and, as a
# stream ends, appends the usage the provider reported on it.
DSH_USAGE_TAP = """\
const { appendFileSync } = require("node:fs");
const send = globalThis.fetch;
globalThis.fetch = async (...args) => {
  const response = await send(...args);
  if (!response.body || !(response.headers.get("content-type") ?? "").includes("text/event-stream")) return response;
  const decoder = new TextDecoder();
  let pending = "";
  let usage;
  let recorded = false;
  // The client stops reading at [DONE] and cancels the stream, so the usage is recorded there.
  const record = () => {
    if (recorded || usage?.completion_tokens === undefined) return;
    recorded = true;
    const reasoning = usage.completion_tokens_details?.reasoning_tokens ?? null;
    appendFileSync(process.env.TASKBENCH_DSH_USAGE, JSON.stringify({ output: usage.completion_tokens, reasoning }) + "\\n");
  };
  const tap = new TransformStream({
    transform(chunk, controller) {
      pending += decoder.decode(chunk, { stream: true });
      const lines = pending.split("\\n");
      pending = lines.pop();
      for (const line of lines) {
        if (line.startsWith("data: [DONE]")) record();
        else if (line.startsWith("data: {")) usage = JSON.parse(line.slice(6)).usage ?? usage;
      }
      controller.enqueue(chunk);
    },
    flush: record,
  });
  return new Response(response.body.pipeThrough(tap), response);
};
"""

# Loaded into the dsh process with NODE_OPTIONS: when dsh stores an image it read (read_image), it syncs every
# folder above its DSH_HOME up to / (dsh-attachment-local's ensureDurableHome, which has no setting for where
# it stops), each opened read-only, and opening a folder is reading it, which the sandbox refuses above the
# run's temp folder, which holds DSH_HOME (TASKBENCH_DSH_TOP). Each such open opens that folder instead, which
# dsh syncs: no folder outside the run is opened. Only in the dsh process: the variable is gone before it
# starts any program.
DSH_SANDBOX_SYNC = """\
const fs = require("node:fs");
const { dirname, resolve } = require("node:path");
const top = process.env.TASKBENCH_DSH_TOP;
delete process.env.TASKBENCH_DSH_TOP;
if (top !== undefined) {
  const above = new Set();
  for (let folder = top; dirname(folder) !== folder; folder = dirname(folder)) above.add(dirname(folder));
  const open = fs.promises.open;
  fs.promises.open = (path, flags, ...rest) =>
    open(typeof path === "string" && flags === fs.constants.O_RDONLY && above.has(resolve(path)) ? top : path, flags, ...rest);
  require("node:module").syncBuiltinESMExports();
}
"""


# Every kind of event dsh 0.2.2-rc.1 prints with --json, by its type and, for a status, its phase:
# projectJsonRun in @deepseek-ai/dsh-headless/lib/json-stream-*.js, and the error event of its lib/index.js. On
# an upgrade, list them again. DshRelay profiles the steps from them; run_dsh reads final and error; these carry
# nothing either needs: the opening session event (run_dsh reads the session from final), a turn's start and end
# (final carries the turn's reason), and a step's text and reasoning (its trace comes from the session record).
DSH_EVENTS_IGNORED = {("session", None), ("status", "turn_start"), ("status", "turn_end")}
DSH_EVENTS = DSH_EVENTS_IGNORED | {("status", "step_start"), ("status", "step_end"), ("text", None), ("thinking", None), ("tool_call", None), ("tool_result", None)}
# Every kind of record its session holds after the header: KNOWN_SESSION_EVENT_TYPES in
# @deepseek-ai/dsh-session/lib/types/known-event-types.js (generated from every SessionEventMap member; dsh refuses
# to read a log holding another type not marked ignorable) and the experimental plugin records its packages
# declare (PluginRecordMap). On an upgrade, list them again. dsh_trace relays the kinds it handles; these carry
# nothing the trace needs, each for its reason.
DSH_RECORDS_IGNORED = {
    "turn/start": "a turn's start; its end gives the subagent's",
    "step/start": "a step's start; the main agent's steps are profiled from its events",
    "step/end": "a step's end; the main agent's steps are profiled from its events",
    "user/message": "the prompt or a turn dsh injected, which run.py reads from its requests",
    "developer/message": "a turn dsh injected, which run.py reads from its requests",
    "system/message": "the system prompt, which run.py reads from its requests",
    "agent/inbox/spliced": "messages dsh spliced into its input, which run.py reads from its requests",
    "request/header": "a request's settings and tools, which run.py reads from its requests",
    "request/context": "a request's route, which its requests carry",
    "llm/retry-started": "the end of a retry's wait, after its llm/retry",
    "compaction/start": "a compaction's start; its summary, prune or end is relayed",
    "tool/ptc-dispatch-start": "a tool call run_code's program made, which never enters the context; run_code comes as any tool",
    "tool/ptc-dispatch": "a tool call run_code's program made, which never enters the context; run_code comes as any tool",
    "job/registered": "a background job's start; its tool call and result come as any tool's",
    "job/settled": "a background job's end, which dsh tells the model of in a turn it injects",
    "approval/asked": "an approval asked; headless refuses what needs one, and the refusal is that tool's result",
    "approval/decided": "an approval decided; the refusal or the run is that tool's result",
    "approval/policy": "its approval policy",
    "permission/preset": "its permission preset",
    "sandbox/mode": "its sandbox mode",
    "plan/mode": "its plan mode",
    "model/selection": "the model its next steps use, which its requests name",
    "subagent/model-selection-policy": "the model policy of subagents",
    "subagent/catalog": "the subagents it may start",
    "subagent/descriptor": "a subagent's description; its session is traced from its own record",
    "agent-preset/selected": "the agent preset selected",
    "session/title": "the session's title",
    "session/title-llm-request": "the session-titling call, which the run turns off",
    "session/end-seed": "the end of the records a session was seeded with",
    "session-log-deepseek/delivery-accepted": "a delivery of its log to DeepSeek",
    "web/deepseek-search-llm-request": "a call of its DeepSeek web search; the search comes as any tool",
    "command/run": "a slash command, which a person types; the run's prompt is none",
    "command/done": "a slash command's end",
    "hook/invoked": "a hook's run; what a hook adds is in the requests run.py reads",
    "hook/result": "a hook's result; what a hook adds is in the requests run.py reads",
    "goal/change": "the session's goal",
    "schedule/change": "its schedule of prompts",
    "todo/write": "its to-do list, written by a tool that comes as any tool",
    "deliverables/presented": "files presented to a person",
    "feedback/record": "a person's feedback",
    "feedback/message-put": "a person's feedback on a message",
    "feedback/message-delete": "a person's feedback withdrawn",
    "team/member": "an agent team's member, which the run starts none of",
    "team/message/queued": "an agent team's message, which the run sends none of",
    "team/message/delivered": "an agent team's message, which the run sends none of",
    "team/task": "an agent team's task, which the run has none of",
    "tool-workflow/run-start": "a workflow, whose tool the run turns off",
    "tool-workflow/run-end": "a workflow, whose tool the run turns off",
    "tool-workflow/agent-start": "a workflow's agent, whose tool the run turns off",
    "tool-workflow/agent-end": "a workflow's agent, whose tool the run turns off",
    "working-directory/change": "its working folder, changed by a tool that comes as any tool",
    "workspace/changes": "the workspace files the session changed, which the run keeps in workspace/",
    "plugin:action-cards/decision": "an action card a person dismissed",
    "plugin:client-ui-forge/worktree": "a worktree its forge UI made",
    "plugin:forge-session/binding": "a change request bound to the session",
    "plugin:translator/request": "a translation for its UI",
    "plugin:translator/result": "a translation for its UI",
}
# Every kind of content block a message holds: ContentBlockMap in @deepseek-ai/dsh-llm 0.2.2-rc.1's
# lib/types/types.d.ts. On an upgrade, list them again. In an assistant message dsh_trace relays text and
# reasoning and keeps a tool call for its result; these fail the run, each for its reason.
DSH_ASSISTANT_BLOCKS = {"text", "reasoning", "tool-call"}
DSH_ASSISTANT_BLOCKS_REFUSED = {
    "image": "an image in the model's reply, which the relay does not relay (pi-ai's replies hold none)",
    "file": "a file in the model's reply, which the relay does not relay (pi-ai's replies hold none)",
    "tool-addition": "a tool made active, which belongs in a developer message, not the model's reply",
    "tool-removal": "a tool removed, which belongs in a developer message, not the model's reply",
}
DSH_RECORDS = set(DSH_RECORDS_IGNORED) | {
    "assistant/message", "assistant/attempt", "tool/call", "tool/result", "turn/end", "llm/retry",
    "compaction/summary", "compaction/prune", "compaction/end", "image/offload",
}


class DshRelay:
    """dsh reports a model call when it commits it, with no streamed tokens: a call runs from its step's
    start to its first committed text, reasoning or tool call, and has no time to first token."""

    def __init__(self, tap: Path) -> None:
        self.tap = tap
        # The tap's line of the main agent's last response: its next one ends after it (subagents' interleave).
        self.last = -1
        self.profiler = StreamProfiler()
        self.unmetered: list[int] = []

    def __call__(self, event: dict[str, Any]) -> None:
        kind = event.get("type")
        if (kind, event.get("phase")) not in DSH_EVENTS:
            raise RuntimeError(f"dsh printed an event of a kind the relay does not know: {json.dumps(event)[:500]}")
        if kind in {"text", "thinking", "tool_call"}:
            self.profiler.model_end()
        if kind == "tool_call":
            self.profiler.tool_start(event["callId"], event["tool"])
        elif kind == "tool_result":
            self.profiler.tool_end(event["callId"], is_error=event["status"] != "completed")
        elif kind == "status" and event.get("phase") == "step_start":
            self.profiler.model_start()
        elif kind == "status" and event.get("phase") == "step_end" and self._request_failed(event):
            # A step whose request the provider refused (e.g. a 401): all-zero usage and no streamed
            # response. A failed attempt, not a call; its time is the step's model time.
            self.profiler.model_end(error="the provider refused the request")
            emit_step(self.profiler.close())
        elif kind == "status" and event.get("phase") == "step_end":
            # dsh leaves out a step's usage when it is not known whole: that step's call is a failed attempt.
            self.profiler.model_end(error=None if "usage" in event else "dsh reported no usage for the step")
            if "usage" in event:
                raw = event["usage"]
                self.profiler.usage(messages_usage(raw["inputTokens"], raw["outputTokens"], raw.get("cacheReadTokens", 0), raw.get("cacheWriteTokens", 0), self._reasoning(raw["outputTokens"])))
            else:
                self.unmetered.append(event["step"])
            emit_step(self.profiler.close())

    def _candidates(self, output_tokens: int) -> list[tuple[int, dict[str, Any]]]:
        """The responses recorded since the main agent's last one that carried ``output_tokens``."""
        lines = self.tap.read_text(encoding="utf-8").splitlines() if self.tap.exists() else []
        recorded = [(index, json.loads(line)) for index, line in enumerate(lines) if index > self.last]
        return [(index, response) for index, response in recorded if response["output"] == output_tokens]

    def _request_failed(self, event: dict[str, Any]) -> bool:
        usage = event.get("usage")
        return usage is not None and not usage["inputTokens"] and not usage["outputTokens"] and not self._candidates(0)

    def _reasoning(self, output_tokens: int) -> int | None:
        """The step's reasoning tokens: its response's, the first recorded since the main agent's last one
        with the step's output tokens; a subagent's response may share them only with the same reasoning."""
        candidates = self._candidates(output_tokens)
        if not candidates:
            raise RuntimeError(f"dsh finished a step with {output_tokens} output tokens but no streamed response recorded them")
        if len({response["reasoning"] for _, response in candidates}) > 1:
            raise RuntimeError(f"dsh finished a step with {output_tokens} output tokens, which responses with different reasoning tokens carried")
        self.last, response = candidates[0]
        return response["reasoning"]


def _dsh_parts(content: list[dict[str, Any]]) -> str:
    """A dsh message's content: its text blocks as they are, any other block (an image) as its JSON."""
    return "".join(block["text"] if block["type"] == "text" else json.dumps(block) for block in content)


def dsh_session(home: Path, session: str) -> Path:
    """The record of dsh's session ``session`` (a subagent's is named by its id)."""
    found = list((home / "sessions").glob(f"*/{session}/session.v*.jsonl.zstd"))
    if len(found) != 1:
        raise RuntimeError(f"dsh recorded {len(found)} session files for {session}")
    return found[0]


def dsh_records(session: Path) -> list[str]:
    """A session record's lines (zstd-compressed JSONL, which dsh's own Node reads): its header, then its records."""
    unpacked = subprocess.run(
        ["node", "-e", "process.stdout.write(require('zlib').zstdDecompressSync(require('fs').readFileSync(process.argv[1])))", str(session)],
        capture_output=True, check=True,
    )
    return jsonl(unpacked.stdout.decode())


# What dsh's subagent and subagent_fork tools answer: their output, the started subagent's id, rendered.
DSH_STARTED = re.compile(r"started subagent (\S+)")


def dsh_trace(session: Path, subagent: str | None = None) -> list[tuple[str, str, str]]:
    """Relay the trace from a dsh session record, each event at its record's time, as ``subagent``'s when
    it is that subagent's session: a committed model call, its reasoning, text and tool calls, the tools'
    whole results, a discarded attempt dsh retried, a request it retried, and its compactions; then that subagent's end, at its
    last turn's end, with its last message. The subagents it started: each its id, the id of the call
    that started it, and the prompt it was given."""
    nested = {} if subagent is None else {"parent": subagent}
    calls: dict[str, dict[str, Any]] = {}
    started: list[tuple[str, str, str]] = []
    final, ended = "", None
    for line in dsh_records(session)[1:]:  # after the session's header, every record is timed
        record = json.loads(line)
        kind, data, at = record["type"], record.get("data"), record["time"] / 1000
        if kind not in DSH_RECORDS:
            raise RuntimeError(f"dsh's session holds a record of a kind the relay does not know: {line[:500]}")
        if kind == "assistant/message":
            emit({"type": "call", "at": at, **nested})
            final = ""
            for block in data["message"]["content"]:
                if block["type"] in DSH_ASSISTANT_BLOCKS_REFUSED:
                    raise RuntimeError(f"dsh's session holds a {block['type']} block in an assistant message, {DSH_ASSISTANT_BLOCKS_REFUSED[block['type']]}: {line[:500]}")
                if block["type"] not in DSH_ASSISTANT_BLOCKS:
                    raise RuntimeError(f"dsh's session holds an assistant message block of a kind the relay does not know: {line[:500]}")
                if block["type"] in {"reasoning", "text"}:
                    emit({"type": "delta", "kind": "content" if block["type"] == "text" else "reasoning", "text": block["text"], "at": at, **nested})
                    final += block["text"] if block["type"] == "text" else ""
                elif block["type"] == "tool-call":
                    calls[block["id"]] = block
        elif kind == "tool/call":
            emit({"type": "tool_start", "id": data["callId"], "name": data["name"], "at": at, **nested})
        elif kind == "tool/result":
            message = data["message"]
            call, output = calls[message["toolCallId"]], _dsh_parts(message["content"])
            failed = message.get("isError") is True
            emit({"type": "tool", "id": call["id"], "name": call["name"], "arguments": call["arguments"], "output": output, "is_error": failed, "at": at, **nested})
            if call["name"] in {"subagent", "subagent_fork"} and not failed:
                started.append((DSH_STARTED.fullmatch(output).group(1), call["id"], json.loads(call["arguments"])["prompt"]))
        elif kind == "assistant/attempt":
            # What the attempt's stream held besides its deltas: its error, its finish.
            settled = [entry["chunk"] for entry in data["stream"] if entry["type"] == "chunk"]
            emit({"type": "note", "kind": "retry", "text": f"dsh discarded step {data['step']}'s attempt and tried again: {json.dumps(settled)}", "at": at, **nested})
        elif kind == "compaction/summary":
            emit({"type": "note", "kind": "compaction", "text": _dsh_parts(data["summary"]), "at": at, **nested})
        elif kind == "compaction/prune":
            emit({"type": "note", "kind": "compaction", "text": f"dsh pruned tool results from its context: {json.dumps(data)}", "at": at, **nested})
        elif kind == "compaction/end" and data.get("error"):
            emit({"type": "note", "kind": "error", "text": f"dsh's compaction failed: {data['error']}", "at": at, **nested})
        elif kind == "llm/retry":
            emit({"type": "note", "kind": "retry", "text": f"dsh waits and sends the request again after a failure: {json.dumps(data)}", "at": at, **nested})
        elif kind == "image/offload":
            emit({"type": "note", "kind": "compaction", "text": f"dsh offloaded images from its context: {json.dumps(data)}", "at": at, **nested})
        elif kind == "turn/end":
            ended = at
    if subagent is not None and ended is not None:
        emit({"type": "subagent_end", "id": subagent, "output": final, "at": ended})
    return started


def run_dsh(workspace: Path, prompt: str, options: dict[str, Any]) -> dict[str, Any]:
    model, provider = required(options, "model"), required(options, "provider")
    key, base_url = required(options, "api_key_env"), required(options, "base_url")
    version = npm_version("dsh")
    # A patch over the headless profile: no title call, the system prompt (dsh's persona prefix in place of
    # its own, and no harness identity line; its tool guidance and runtime context stay), and the route
    # and model fresh agents start on.
    patch = (
        "- id: session-title-llm\n  disabled: true\n"
        # A single agent loop: dsh's tools that start, message or orchestrate other agents are off.
        + "".join(f"- id: {plugin}\n  disabled: true\n" for plugin in ("tool-subagent", "tool-subagent-fork", "tool-subagent-control", "tool-workflow"))
        +
        f"- id: system-prompt\n  config:\n    personaPrefix: {json.dumps(required(options, 'system_prompt'))}\n    includeHarnessIdentity: false\n"
        f"- id: llm-pi-ai\n  config:\n    providers:\n      {json.dumps(provider)}:\n        apiKeyEnv: {json.dumps(key)}\n"
        f"        baseURL: {json.dumps(base_url)}\n"
        f"        models:\n          - id: {json.dumps(model)}\n            contextWindow: {int(required(options, 'context_window'))}\n"
        f"            input: {json.dumps(input_modalities(options))}\n"
        f"- id: agent-default-model\n  config:\n    provider: {json.dumps(provider)}\n    model: {json.dumps(model)}\n"
        # A variant's MCP servers, one mcp-client plugin each, which fails dsh's start when its server does not start.
        + "".join(
            f"- insert:\n    - id: {json.dumps(f'mcp-{name}')}\n      name: '@deepseek-ai/dsh-mcp-client'\n      config: "
            + json.dumps({"serverName": name, "transport": "stdio", **server, "toolCallTimeoutMs": int(required(options, "tool_timeout")) * 1000, "failOnStartupError": True}) + "\n"
            for name, server in mcp_servers(options).items()
        )
    )
    final: dict[str, Any] | None = None

    def on_event(event: dict[str, Any]) -> None:
        nonlocal final
        if event.get("type") == "error":
            raise RuntimeError(f"dsh failed: {event.get('message')}")
        if event.get("type") == "final":
            final = event
        else:
            relay(event)

    try:
        with tempfile.TemporaryDirectory(prefix="dsh-") as folder:
            home = Path(folder)
            tap = home / "usage.jsonl"
            (home / "usage_tap.cjs").write_text(DSH_USAGE_TAP, encoding="utf-8")
            (home / "sandbox_sync.cjs").write_text(DSH_SANDBOX_SYNC, encoding="utf-8")
            (home / "run.patch.yml").write_text(patch, encoding="utf-8")
            relay = DshRelay(tap)
            # Headless has no one to approve a call: a call that needs approval is refused, not left waiting.
            emit({"type": "prompt", "text": prompt})
            command = [str(NPM / ".bin/dsh"), "--profile", "headless", "--patch", str(home / "run.patch.yml"), "--json", "--approval-policy", "never", "-"]
            env = {
                "DSH_HOME": folder, "TASKBENCH_DSH_USAGE": str(tap), "TASKBENCH_DSH_TOP": str(home.parent),
                "NODE_OPTIONS": f"--require={home / 'usage_tap.cjs'} --require={home / 'sandbox_sync.cjs'} {os.environ.get('NODE_OPTIONS', '')}".strip(),
            }
            raw = Path(required(options, "raw"))
            status, diagnostics = stream_child(command, cwd=workspace, input_text=prompt, on_event=on_event, env=env, tee=raw / "stdout")
            if final is None:
                raise RuntimeError(diagnostics or f"dsh exited with status {status} and no final event")
            # dsh's own records: its sessions, the run's and each subagent's (whose id is its session's).
            keep(home / "sessions", raw)
            subagents = [(*item, None) for item in dsh_trace(dsh_session(home, final["sessionId"]))]
            for subagent, call, task, parent in subagents:
                session = dsh_session(home, subagent)
                begun = json.loads(dsh_records(session)[0])["createdAt"] / 1000
                emit({"type": "subagent_start", "id": subagent, "tool_call_id": call, "task": task, "at": begun, **({} if parent is None else {"parent": parent})})
                subagents += [(*item, subagent) for item in dsh_trace(session, subagent)]
    except RuntimeError as error:
        raise HarnessFailure(str(error), version) from error
    reason = final["reason"]
    completed = status == 0 and isinstance(reason, dict) and reason.get("kind") == "completed"
    problems = [] if completed else [f"dsh ended with status {status}, reason {json.dumps(reason)}: {diagnostics}"]
    if relay.unmetered:
        problems.append(f"dsh reported no usage for step(s) {relay.unmetered}, so the tokens are incomplete")
    return done(version, final["text"], relay.profiler.finish(), "; ".join(problems) or None, None)


RUNNERS = {"claude": run_claude, "codex": run_codex, "hermes": run_hermes, "hermes-lean": run_hermes_lean, "dsh": run_dsh}


def main(name: str) -> int:
    """Run runner ``name`` on the one request on stdin, ending with its done or error event."""
    try:
        payload = json.loads(sys.stdin.readline())
        if payload.get("protocol") != PROTOCOL:
            raise ValueError("unsupported runner protocol")
        request, options = payload["request"], payload["options"]
        workspace = Path(request["workspace"]).resolve(strict=True)
        if dsh_sandbox := options.pop("sandbox", None) if name == "dsh" else None:
            # dsh uses the benchmark's outer sandbox, so it does not start a second one.
            os.environ["DSH_PERMISSION_MODE"] = dsh_sandbox
        emit(RUNNERS[name](workspace, request["input"], options))
    except Exception as error:
        print(f"{name} failed: {error}", file=sys.stderr)
        version = getattr(error, "version", None)
        emit({"type": "error", "error": f"{name} failed: {error}", **({"version": version} if version else {})})
    if name in ("hermes", "hermes-lean"):
        # As `hermes -z` ends (hermes_cli.main._exit_after_oneshot): its background threads end with it.
        sys.stderr.flush()
        os._exit(0)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
