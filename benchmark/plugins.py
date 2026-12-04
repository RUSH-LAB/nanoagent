"""Reading a task: tasks/<plugin>/, all a run reads (see :func:`use_cases`), its skill's frontmatter, its
verifiers and its code hash; a case's prepared Python environment; and the HTTPS egress a run may reach.

A verifier is plain code, never a model: standard-library Python holding EXPECTED and check(run).
"""

from __future__ import annotations

import ast
import hashlib
import importlib.util
import ipaddress
import json
import os
import re
import select
import socket
import socketserver
import subprocess
import sys
import threading
import tomllib
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / "tasks"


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


# ---------------------------------------------------------------------------------------------------
# A case's one way out: the hosts it lists.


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


# ---------------------------------------------------------------------------------------------------
# A task: tasks/<plugin>/, self-contained, and all a run reads. skill/<task>/SKILL.md the general how-to;
# use-cases/NNN.json each case, {"prompt": the whole message the agent gets, "verifier":
# "verifiers/verifier_NNN.py"}; and that verifier, standard-library Python holding EXPECTED and check(run).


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


def task_folder(plugin: str) -> Path:
    """tasks/<plugin>/, which must hold use cases: a clear failure for any other folder."""
    folder = TASKS / plugin
    if not (folder / "use-cases").is_dir():
        raise FileNotFoundError(f"tasks/{plugin}/ has no use-cases/: there is no such task")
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
    of EXPECTED, the one ``def check(run):`` and ``if __name__ == "__main__":``; nothing else.
    Otherwise a clear failure. Its check is called through :func:`run_check` with the run's folder: what the
    agent left in run/workspace, its entries in run/transcript.json and its model calls in run/raw."""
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
        raise ValueError(f"{path} line {others[0].lineno}: a verifier holds at module level only imports, EXPECTED, def check(run) and the __main__ guard")
    if len(expected) != 1:
        raise ValueError(f"{path} must assign EXPECTED once at module level: a verifier holds the case's expected answer")
    if len(checks) != 1:
        raise ValueError(f"{path} must define one module-level `def check(run):`")
    if len(guards) > 1:
        raise ValueError(f"{path} has more than one `if __name__ == \"__main__\":`")
    args = checks[0].args
    if [arg.arg for arg in args.posonlyargs + args.args] != ["run"] or args.vararg or args.kwarg or args.kwonlyargs or args.defaults:
        raise ValueError(f"{path}: check must take exactly one argument, run: `def check(run):`")
    spec = importlib.util.spec_from_file_location(f"verifier_{path.parent.parent.name}_{path.stem}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_check(verifier: Any, run: Path) -> dict[str, Any]:
    """A loaded verifier's check(run), on the run's folder, returned as is, which must be exactly {"correct": bool, "reason": str}."""
    verdict = verifier.check(run)
    if not isinstance(verdict, dict) or set(verdict) != {"correct", "reason"} or not isinstance(verdict["correct"], bool) or not isinstance(verdict["reason"], str):
        raise TypeError(f'{verifier.__file__}: check(run) must return {{"correct": bool, "reason": str}}, not {verdict!r}')
    return verdict
