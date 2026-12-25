"""Reading a task: tasks/<category>/<plugin>/, all a run reads (see :func:`use_cases`), its skill's frontmatter, its
verifiers and its code hash; a case's prepared Python environment; and the HTTPS egress a run may reach.

A verifier is plain code, never a model: Python defining EXPECTED and check(run), importing whatever its task's
env/ holds, run by that environment's Python (:func:`judge`).
"""

from __future__ import annotations

import hashlib
import ipaddress
import json
import os
import re
import select
import shutil
import socket
import socketserver
import subprocess
import sys
import tempfile
import threading
import tomllib
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo, available_timezones

import yaml

import rundate

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / "tasks"
# The simulated apps (apps.py), each a folder.
APPS = ROOT / "apps"


# What runs share, apart from outputs/ (which holds only run folders): the cases' Python packages
# (.cache/uv-env) and the upload slots (.cache/upload-slots).
CACHE = ROOT / ".cache"
ENV_CACHE = CACHE / "uv-env"


def env_sync(project: Path, environment: Path, offline: bool, timeout: float = 1800) -> None:
    """The uv project at ``project`` (a task's env/, its .python-version, pyproject.toml and uv.lock) synced into the virtual
    environment ``environment`` (its lock as it is, no download of Python, nothing written to ``project``),
    from ENV_CACHE: online to fill the cache, or offline from it, as every run does."""
    command = ["uv", "sync", "--frozen", "--quiet", *(["--offline"] if offline else [])]
    env = {**{key: value for key, value in os.environ.items() if key in ("PATH", "HOME")}, "UV_CACHE_DIR": str(ENV_CACHE), "UV_PYTHON_DOWNLOADS": "never", "UV_PROJECT_ENVIRONMENT": str(environment)}
    completed = subprocess.run(command, cwd=project, env=env, capture_output=True, text=True, timeout=timeout)
    if completed.returncode:
        raise RuntimeError(f"the environment {project} could not be {'built offline' if offline else 'fetched'}: {(completed.stderr or completed.stdout).strip()[-1000:]}")


def needs_libreoffice(project: Path) -> bool:
    """Whether a task's env/ (``project``) names LibreOffice, the one program of the machine it can ask for beside its
    packages: ``programs = ["libreoffice"]`` in pyproject.toml's table tool.benchmark."""
    table = tomllib.loads((project / "pyproject.toml").read_text(encoding="utf-8")).get("tool", {}).get("benchmark")
    if table not in (None, {"programs": ["libreoffice"]}):
        raise ValueError(f"{project}/pyproject.toml: [tool.benchmark] must be exactly programs = [\"libreoffice\"], not {table!r}")
    return table is not None


def libreoffice() -> Path:
    """This machine's LibreOffice, its program soffice; a clear failure where it is not installed."""
    found = "/Applications/LibreOffice.app/Contents/MacOS/soffice" if sys.platform == "darwin" else shutil.which("soffice")
    if found is None or not Path(found).is_file():
        raise RuntimeError("the task needs LibreOffice, which this machine does not have: brew install --cask libreoffice (macOS) or sudo apt install libreoffice (Linux)")
    return Path(found)


def env_fetch(project: Path) -> None:
    """The LibreOffice of a task that needs it found, and the packages of the uv project at ``project`` fetched online into ENV_CACHE, so a run builds it offline; with
    them all there already, this is only uv's check of its lock. Run, outside any sandbox, before a run starts."""
    if needs_libreoffice(project):
        libreoffice()
    with tempfile.TemporaryDirectory() as scratch:
        env_sync(project, Path(scratch) / "venv", offline=False)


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
    """Copy bytes both ways until either side closes or resets, or both stay idle for five minutes."""
    while True:
        ready, _, _ = select.select([one, other], [], [], 300.0)
        if not ready:
            return
        for source in ready:
            try:
                data = source.recv(65536)
                if not data:
                    return
                (other if source is one else one).sendall(data)
            except (ConnectionResetError, BrokenPipeError):
                return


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
# A task: tasks/<category>/<plugin>/ (<category> its review's folder in feedback/; the task is named by <plugin> alone), self-contained, and all a run reads. skill/<name>/SKILL.md the general how-to; env/ the Python environment every run gets, its .python-version, pyproject.toml and uv.lock;
# use-cases/NNN.json each case, {"prompt": the whole message the agent gets, "verifier":
# "verifiers/verifier_NNN.py", "time_zone": <IANA name>}, maybe with "dates": "relative" (rundate.py) and "apps" (apps.py); and that verifier, Python defining EXPECTED and check(run).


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
    """tasks/<category>/<plugin>/, the one folder of that name holding skill/, which must hold use cases: a clear
    failure for no such folder, for more than one, or for one with no use-cases/."""
    matches = sorted(path.parent for path in TASKS.glob(f"*/{plugin}/skill"))
    if len(matches) != 1:
        found = ", ".join(str(path.relative_to(ROOT)) for path in matches) or "none"
        raise FileNotFoundError(f"task {plugin} must be exactly one tasks/<category>/{plugin}/ with skill/, not: {found}")
    [folder] = matches
    if not (folder / "use-cases").is_dir():
        raise FileNotFoundError(f"{folder.relative_to(ROOT)}/ has no use-cases/: there is no such task")
    return folder


def task_names() -> list[str]:
    """Every task's name, sorted: each tasks/<category>/<plugin>/ with use cases. A name in two categories fails."""
    names = sorted(folder.name for folder in {path.parent.parent for path in TASKS.glob("*/*/use-cases/*.json")})
    if repeated := sorted({name for name in names if names.count(name) > 1}):
        raise ValueError(f"tasks in more than one category of tasks/: {', '.join(repeated)}")
    return names


def task_code_hash(plugin: str) -> str:
    """Which task a run was made with: the code hash (code_hash) of tasks/<category>/<plugin>/, its paths relative
    to that folder (so a category move leaves it unchanged), and of the apps/<app>/ its cases use with the
    shared module they import (imported), so a changed app retires the runs of the tasks that use it and of no other."""
    folder = task_folder(plugin)
    paths = tracked(folder)
    if not paths:
        raise ValueError(f"{folder.relative_to(ROOT)} has no git-tracked files to hash")
    used = apps_used(folder)
    for app in used:
        if not (files := tracked(APPS / app)):
            raise ValueError(f"apps/{app} has no git-tracked files to hash")
        paths += files
    return digest(paths + imported(used), f"{folder.relative_to(ROOT).as_posix()}/")


def apps_used(folder: Path) -> list[str]:
    """The apps the cases of the task at ``folder`` name, sorted."""
    return sorted({app for path in (folder / "use-cases").glob("*.json") for app in json.loads(path.read_text(encoding="utf-8")).get("apps", {})})


def imported(apps: list[str]) -> list[str]:
    """benchmark/sql.py when one of ``apps`` imports it, in a line of its app.py that begins with ``import sql`` or ``from sql import``."""
    return ["benchmark/sql.py"] if any(re.search(r"^(import sql|from sql import)\b", (APPS / app / "app.py").read_text(encoding="utf-8"), re.MULTILINE) for app in apps) else []


def task_code_hashes() -> dict[str, str]:
    """Every made task's task_code_hash, from one listing of tasks/ (the dashboard checks every run against them)."""
    folders: dict[tuple[str, str], list[str]] = {}
    for name in tracked(TASKS):
        folders.setdefault(tuple(name.split("/")[1:3]), []).append(name)
    apps: dict[str, list[str]] = {}
    for name in tracked(APPS):
        apps.setdefault(name.split("/")[1], []).append(name)
    used = {(category, plugin): apps_used(TASKS / category / plugin) for category, plugin in folders if (TASKS / category / plugin / "use-cases").is_dir()}
    if missing := sorted({app for names in used.values() for app in names} - set(apps)):
        raise ValueError(f"apps/ has no git-tracked files to hash for {', '.join(missing)}, which a task uses")
    return {
        plugin: digest([*folders[category, plugin], *(name for app in names for name in apps[app]), *imported(names)], f"tasks/{category}/{plugin}/")
        for (category, plugin), names in used.items()
    }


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
    """One case of a task: tasks/<category>/<plugin>/use-cases/<id>.json."""

    plugin: str
    id: str
    prompt: str
    verifier: Path  # relative to the task's folder
    time_zone: str  # where its person is (IANA): the time zone of the run's clock, and so of its date

    def today(self) -> date:
        """The date now where the case's person is."""
        return datetime.now(ZoneInfo(self.time_zone)).date()

    @property
    def skill(self) -> Path:
        [path] = (task_folder(self.plugin) / "skill").glob("*/SKILL.md")
        return path

    @property
    def env(self) -> Path:
        """The task's env/, self-contained: .python-version (the exact Python), pyproject.toml and uv.lock
        (the exact packages), the Python environment every run of the task gets, built before the harness starts."""
        folder = task_folder(self.plugin) / "env"
        if missing := [name for name in (".python-version", "pyproject.toml", "uv.lock") if not (folder / name).is_file()]:
            raise FileNotFoundError(f"{folder.relative_to(ROOT)}/ has no {' or '.join(missing)}: every task brings its Python environment")
        return folder
    # The files the agent's workspace starts with: each workspace path and its stored file, relative to the task's folder.
    files: tuple[tuple[str, Path], ...] = ()
    # The internet hosts its run may reach (plugins.egress); none by default.
    hosts: tuple[str, ...] = ()
    # Whether its dates move with the run ("dates": "relative"): its prompt and files hold placeholders (rundate.py).
    relative: bool = False
    # The simulated apps its run comes with (apps.py): each app and its data file, relative to the task's folder.
    apps: tuple[tuple[str, Path], ...] = ()

    def app_stored(self, today: date | None) -> dict[str, dict[str, Any]]:
        """Each app's data file, read afresh, a relative case's rendered for a run on ``today``: one object for the apps
        that name one file."""
        folder = task_folder(self.plugin)
        stored = {path: json.loads((folder / path).read_text(encoding="utf-8")) for _, path in self.apps}
        data = {path: rundate.render_json(value, today) if self.relative else value for path, value in stored.items()}
        return {app: data[path] for app, path in self.apps}

    def app_data(self, today: date | None) -> dict[str, dict[str, Any]]:
        """The data each app starts with on a run on ``today``: app_stored, with the text of each file it names (filled),
        still one object for the apps that share it (apps.load)."""
        stored = self.app_stored(today)
        data = {id(value): filled(value, self.app_text) for value in stored.values()}
        return {app: data[id(value)] for app, value in stored.items()}

    def app_text(self, name: str) -> str:
        """The text of a file an app's data names, by its path in use-cases/apps/, exactly as stored."""
        folder = task_folder(self.plugin) / "use-cases" / "apps"
        if ".." in Path(name).parts or not (folder / name).resolve().is_relative_to(folder.resolve()) or not (folder / name).is_file():
            raise ValueError(f"{name!r} is no file under use-cases/apps/")
        try:
            return (folder / name).read_bytes().decode("utf-8")
        except UnicodeDecodeError:
            raise ValueError(f"{name!r} is not UTF-8 text") from None

    def inputs(self, today: date | None) -> tuple[str, dict[str, bytes]]:
        """What the agent is given on a run on ``today``: the prompt and each workspace file's bytes, a relative
        case's rendered (rundate.render; ``today`` is unused for any other). A relative case's files are text: a
        file that is not UTF-8 fails."""
        folder = task_folder(self.plugin)
        stored = {name: (folder / path).read_bytes() for name, path in self.files}
        if not self.relative:
            return self.prompt, stored
        rendered = {}
        for name, data in stored.items():
            try:
                text = data.decode("utf-8")
            except UnicodeDecodeError:
                raise ValueError(f"{self.plugin} case {self.id}: {name} is not UTF-8 text, so it cannot hold relative dates") from None
            rendered[name] = rundate.render(text, today).encode("utf-8")
        return rundate.render(self.prompt, today), rendered


def filled(value: Any, text: Callable[[str], Any]) -> Any:
    """An app's data with ``text(path)`` in the place of each {"file": path} in it."""
    if isinstance(value, dict):
        return text(value["file"]) if set(value) == {"file"} and isinstance(value["file"], str) else {key: filled(item, text) for key, item in value.items()}
    return [filled(item, text) for item in value] if isinstance(value, list) else value


# A hostname: dot-separated labels of lowercase letters, digits and inner hyphens, its last one not all digits (no IPv4 address).
HOSTNAME = re.compile(r"(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z](?:[a-z0-9-]{0,61}[a-z0-9])?")


TIME_ZONES = available_timezones()


# An app's name, also its MCP server's: what every harness takes (dsh's mcp-client allows the fewest).
APP_NAME = re.compile(r"[A-Za-z0-9_-]{1,32}")


def use_cases(plugin: str) -> list[UseCase]:
    """A task's cases, each with exactly the keys prompt, verifier and time_zone (where its person is, an IANA name), and maybe files: {workspace path: a
    stored file under use-cases/files/}, both relative and inside the workspace and the task, hosts:
    the hostnames its run may reach, each a name (no wildcard, no IP address), dates: "relative", when its
    dates move with the run (rundate.py), and apps: {app: its data, a JSON file under use-cases/apps/, one for apps that share it}, each app a folder of
    apps/ (apps.py)."""
    folder = task_folder(plugin)
    cases = []
    for path in sorted((folder / "use-cases").glob("*.json")):
        value = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(value, dict) or set(value) - {"files", "hosts", "dates", "apps"} != {"prompt", "verifier", "time_zone"} or not all(isinstance(value[key], str) for key in ("prompt", "verifier", "time_zone")):
            raise ValueError(f"{path} must be exactly {{\"prompt\": <text>, \"verifier\": <path>, \"time_zone\": <IANA name>}}, maybe with \"files\", \"hosts\", \"dates\" and \"apps\"")
        if value["time_zone"] not in TIME_ZONES:
            raise ValueError(f"{path}: time_zone must be an IANA time zone such as America/Chicago, not {value['time_zone']!r}")
        if value.get("dates", "relative") != "relative":
            raise ValueError(f"{path}: dates, when given, is \"relative\", not {value['dates']!r}")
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
        apps = value.get("apps", {})
        if not isinstance(apps, dict) or not apps and "apps" in value:
            raise ValueError(f"{path}: apps must map each app to its data file")
        for app, stored in apps.items():
            if not APP_NAME.fullmatch(app) or not (APPS / app / "app.py").is_file():
                raise ValueError(f"{path}: there is no app {app}: apps/{app}/ holds no app.py")
            if not isinstance(stored, str) or Path(stored).parts[:2] != ("use-cases", "apps") or ".." in Path(stored).parts or not (folder / stored).is_file():
                raise ValueError(f"{path}: {app}'s data must be a file under use-cases/apps/, not {stored!r}")
        cases.append(UseCase(plugin, path.stem, value["prompt"], Path(value["verifier"]), value["time_zone"], tuple((name, Path(stored)) for name, stored in sorted(files.items())), tuple(hosts), "dates" in value, tuple((app, Path(stored)) for app, stored in sorted(apps.items()))))
        for app, stored in apps.items():
            try:
                filled(json.loads((folder / stored).read_text(encoding="utf-8")), cases[-1].app_text)
            except ValueError as error:
                raise ValueError(f"{path}: {app}'s data {stored}: {error}") from error
    return cases


# What judge_all runs in the task's Python, for each job it reads from stdin: for a relative case, rundate.py as
# the module rundate with its today the job's date; the verifier file imported afresh with its own folder first on
# sys.path, then its EXPECTED and, given a run's folder, check(run), all written as one JSON list to the stdout it
# started with. What the verifier, or a process it starts, prints goes to stderr.
JUDGE = """
import datetime, importlib.util, inspect, json, os, sys, time
from pathlib import Path
out = os.fdopen(os.dup(1), "w")
os.dup2(2, 1)
path = Path(sys.argv[1])
spec = importlib.util.spec_from_file_location("rundate", sys.argv[2])
rundate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rundate)
sys.path.insert(0, str(path.parent))
results = []
for job in json.load(sys.stdin):
    # Each job imports the verifier and its folder's modules afresh, rundate's today its own date.
    for name, loaded in list(sys.modules.items()):
        if name == "rundate" or path.parent in Path(getattr(loaded, "__file__", None) or "/").parents:
            del sys.modules[name]
    if job["today"]:
        rundate.today = datetime.date.fromisoformat(job["today"])
        sys.modules["rundate"] = rundate
    started = time.monotonic()
    spec = importlib.util.spec_from_file_location(f"verifier_{path.parent.parent.name}_{path.stem}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    seconds = time.monotonic() - started
    if not hasattr(module, "EXPECTED"):
        raise SystemExit(f"{path} must define EXPECTED: a verifier holds the case's expected answer")
    if not callable(getattr(module, "check", None)) or list(inspect.signature(module.check).parameters) != ["run"]:
        raise SystemExit(f"{path} must define `def check(run):` with exactly one argument, run")
    if job["make"] and hasattr(module, "right_workspace"):
        module.right_workspace(Path(job["run"]) / "workspace", module.EXPECTED)
    results.append({"expected": module.EXPECTED, "seconds": seconds, "check": module.check(Path(job["run"])) if job["run"] else None})
json.dump(results, out)
out.close()
"""


def judge_all(path: Path, environment: Path, jobs: list[tuple[date | None, Path | None, bool]]) -> list[dict[str, Any]]:
    """A case's verifier file run in ``environment``, its task's env/ synced by :func:`env_sync` (the Python the
    agent got), by its python, isolated (``-I``), with only the verifier's own folder importable, once for each
    job (today, run, make), in one process: given ``today`` (a relative case's run date), with the module rundate,
    its today that date; ``{"expected": EXPECTED, "seconds": the time to load it, computing EXPECTED, "check":
    check(run)}``, check on the run's folder (what the agent left in run/workspace, its entries in
    run/transcript.json and its model calls in run/raw), null without ``run``. ``make`` (check.py's made-up runs)
    first has the verifier's right_workspace(workspace, EXPECTED), if it defines one, make the result in the
    run's workspace with the task's tools. The verifier must define EXPECTED, which JSON holds, and check(run),
    which returns exactly {"correct": bool, "reason": str}; a verifier that fails or returns anything else is a
    clear failure."""
    command = [str(environment / "bin" / "python"), "-I", "-c", JUDGE, str(path), rundate.__file__]
    env = {key: value for key, value in os.environ.items() if key in ("PATH", "HOME")}
    given = json.dumps([{"today": today and today.isoformat(), "run": run and str(run), "make": make} for today, run, make in jobs])
    completed = subprocess.run(command, cwd=ROOT, env=env, input=given, capture_output=True, text=True)
    if completed.returncode:
        raise RuntimeError(f"the verifier {path} failed: {completed.stderr.strip()[-2000:]}")
    judged = json.loads(completed.stdout)
    for (_, run, _), result in zip(jobs, judged):
        verdict = result["check"]
        if run is not None and (not isinstance(verdict, dict) or set(verdict) != {"correct", "reason"} or not isinstance(verdict["correct"], bool) or not isinstance(verdict["reason"], str)):
            raise TypeError(f'{path}: check(run) must return {{"correct": bool, "reason": str}}, not {verdict!r}')
    return judged


def judge(path: Path, environment: Path, today: date | None, run: Path | None = None) -> dict[str, Any]:
    """:func:`judge_all` of one job: the verifier, given ``today`` (a relative case's run date), on ``run``."""
    return judge_all(path, environment, [(today, run, False)])[0]
