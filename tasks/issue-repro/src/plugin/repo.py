"""Setting an instance up and pinning it.

``pin_instance`` is the task's reference tool: offline, it pins the catalog's digests of the
instance's bug report, fix and checkout, the sources the judge may take the fix from, the key the
judge signs with, and the digest of any judgement the workspace already held before this run.

``start_instance`` sets the instance up for this run. Two threads work at once: one takes the bug
report from the plugin's bundle (checked against its digest), downloads the repository at the buggy
commit from GitHub, checks its file list and protected tree against the catalog and commits it to
git; the other unpacks the instance's CPython
and installs the hashed, wheel-only lock into a virtual environment. The checkout, the environment
and the run records live in a scratch folder outside the workspace (a checkout of Django has more
files than the host writes back from a workspace); the workspace holds only ``issue.md``,
``reproduction/`` (the changed tests as judged) and ``.judge/``. Set-up keeps running between calls:
a call that runs out of its budget answers ``complete: false`` and the next call waits for it."""

from __future__ import annotations

import hashlib
import io
import json
import os
import re
import secrets
import shutil
import subprocess
import tarfile
import tempfile
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

from contract import InstanceInput, PinOutput, StartOutput
from plugin import catalog, pythons, upstream
from plugin.catalog import KEY_SALT, Instance
from plugin.common import (
    ARTIFACT_PARTS,
    JUDGE_DIR,
    LINE_WIDTH,
    PROTECTED_BASENAMES,
    RUNNERS_DIR,
    TASK_DIR,
    TEST_FILE_NAME,
    clean_env,
    has_artifact_part,
    is_protected,
    run,
    scrub,
    sha256_bytes,
    sha256_file,
    site_packages,
    tree_hash,
    uv_pip_install,
    uv_venv,
    venv_python,
)

MAX_ARCHIVE_BYTES = 96 << 20
MAX_CHECKOUT_FILE = 32 << 20
ISSUE_LIMIT = 4000
MAX_TOP_LEVEL = 30
MAX_RELATED = 10
MAX_DEFINITIONS = 6
HEAD_LINES = 20
# One call's budget, inside the hosted limit per tool call; set-up keeps going and the next call waits.
BUDGET = 140.0
READY = "ready.json"
ISSUE_FILE = "issue.md"
REPRODUCTION = "reproduction"
PRISTINE = "pristine"
JUDGEMENT = "judgement.json"
STALE = ("judgement.json", "tests.diff", "progress.json", READY)
VENV_MARKER = "nanoagent-venv.json"
SCRATCH_PREFIX = "nanoagent-issue-repro-"
SCRATCH_MAX_AGE = 24 * 3600  # another workspace's scratch folder older than this is removed
SCRATCH_BASE: Path | None = None  # set by tests and the build pipeline
GIT_ENV = {
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_CONFIG_GLOBAL": "/dev/null",
    "GIT_TERMINAL_PROMPT": "0",
    "GIT_AUTHOR_NAME": "nanoagent",
    "GIT_AUTHOR_EMAIL": "nanoagent@localhost",
    "GIT_COMMITTER_NAME": "nanoagent",
    "GIT_COMMITTER_EMAIL": "nanoagent@localhost",
    "GIT_AUTHOR_DATE": "2000-01-01T00:00:00Z",
    "GIT_COMMITTER_DATE": "2000-01-01T00:00:00Z",
}


# ----- Where things are -----


def scratch_base(workspace: Path) -> Path:
    """The scratch folder of ``workspace``, outside it: under the temp directory, named by the workspace's path."""
    if SCRATCH_BASE is not None:
        return SCRATCH_BASE
    digest = hashlib.sha256(str(workspace.resolve()).encode("utf-8")).hexdigest()
    return Path(tempfile.gettempdir()) / f"{SCRATCH_PREFIX}{digest}"


@dataclass(frozen=True)
class Layout:
    """Every path of one instance in one workspace: the reports in the workspace, the checkout and
    its environment in the scratch folder."""

    workspace: Path
    instance_id: str

    @property
    def root(self) -> Path:
        return self.workspace / TASK_DIR / self.instance_id

    @property
    def judge_dir(self) -> Path:
        return self.root / JUDGE_DIR

    @property
    def ready(self) -> Path:
        return self.judge_dir / READY

    @property
    def issue_file(self) -> Path:
        return self.root / ISSUE_FILE

    @property
    def reproduction(self) -> Path:
        return self.root / REPRODUCTION

    @property
    def pristine(self) -> Path:
        return self.judge_dir / PRISTINE

    @property
    def base(self) -> Path:
        return scratch_base(self.workspace)

    @property
    def scratch(self) -> Path:
        return self.base / self.instance_id

    @property
    def repo(self) -> Path:
        return self.scratch / "repo"

    @property
    def venv(self) -> Path:
        return self.scratch / "venv"

    @property
    def home(self) -> Path:
        return self.scratch / "home"

    @property
    def runs(self) -> Path:
        return self.scratch / "runs"

    @property
    def lock(self) -> Path:
        return self.scratch / "requirements.lock"


def layout_of(workspace: Path, instance_id: str) -> Layout:
    return Layout(workspace=workspace, instance_id=instance_id)


def tidy_scratch(keep: Path) -> None:
    """Remove other workspaces' scratch folders that have not been touched for a day."""
    base = keep.parent
    if not base.is_dir():
        return
    now = time.time()
    for path in base.iterdir():
        if path == keep or not path.name.startswith(SCRATCH_PREFIX) or not path.is_dir():
            continue
        try:
            if now - path.stat().st_mtime > SCRATCH_MAX_AGE:
                shutil.rmtree(path, ignore_errors=True)
        except OSError:
            continue


# ----- The archive -----


def extract(data: bytes, dest: Path) -> None:
    """Extract a GitHub archive (one top folder) into ``dest`` without that top folder."""
    try:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
            members = archive.getmembers()
            tops = {member.name.split("/", 1)[0] for member in members}
            if len(tops) != 1:
                raise RuntimeError("the archive does not hold exactly one top folder")
            top = tops.pop()
            kept = []
            for member in members:
                if not (member.isfile() or member.isdir() or member.issym()):
                    raise RuntimeError(f"the archive holds an unexpected entry: {member.name}")
                if member.isfile() and member.size > MAX_CHECKOUT_FILE:
                    raise RuntimeError(f"the archive holds a file over {MAX_CHECKOUT_FILE >> 20} MB: {member.name}")
                member.name = member.name[len(top) :].lstrip("/")
                if member.name:
                    kept.append(member)
            dest.mkdir(parents=True, exist_ok=True)
            archive.extractall(dest, members=kept, filter="data")
    except tarfile.TarError as error:
        raise RuntimeError(f"the repository archive is not a .tar.gz: {error}") from None


def post_setup(repo: Path, items: tuple[tuple[str, str], ...]) -> None:
    """Write the files the checkout needs but the archive lacks (a version module setuptools_scm
    would generate, say); they are part of the checkout from then on, pinned and committed."""
    for path, content in items:
        target = repo / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")


def tracked_files(repo: Path) -> list[str]:
    """Every regular file of the checkout, sorted, as posix paths; tool folders left out."""
    found: list[str] = []
    for dirpath, dirnames, filenames in os.walk(repo):
        dirnames[:] = sorted(name for name in dirnames if name not in ARTIFACT_PARTS)
        folder = Path(dirpath)
        for name in filenames:
            if name in ARTIFACT_PARTS:
                continue
            path = folder / name
            if path.is_file():
                found.append(path.relative_to(repo).as_posix())
    return sorted(found)


def tracked_text(files: list[str]) -> str:
    return "".join(f"{path}\n" for path in files)


def protected_paths(files: list[str], test_dirs: tuple[str, ...]) -> list[str]:
    return [path for path in files if is_protected(path, test_dirs)]


def digests(repo: Path, test_dirs: tuple[str, ...]) -> tuple[list[str], str, str]:
    """The tracked files, the sha256 of their list and the protected tree hash."""
    files = tracked_files(repo)
    return files, sha256_bytes(tracked_text(files).encode("utf-8")), tree_hash(repo, protected_paths(files, test_dirs))


# ----- git -----


def git_home(repo: Path) -> Path:
    return repo.parent / "home"


def git_env(home: Path) -> dict[str, str]:
    return {**clean_env(home), **GIT_ENV}


def git(repo: Path, *args: str, timeout: float = 120, tail: int | None = 40) -> str:
    result = run(["git", *args], cwd=repo, env=git_env(git_home(repo)), timeout=timeout, tail=tail)
    if result.exit_code:
        raise RuntimeError(f"git {args[0]} failed: {scrub(result.output, (str(repo), 'repo'))}")
    return result.output


def git_bytes(repo: Path, *args: str, timeout: float = 60) -> bytes | None:
    """``git <args>``'s exact stdout, or None when it fails (a path not in HEAD, say)."""
    completed = subprocess.run(["git", *args], cwd=str(repo), env=git_env(git_home(repo)), capture_output=True, timeout=timeout, check=False)
    return completed.stdout if completed.returncode == 0 else None


def init_git(repo: Path) -> None:
    """Commit the checkout as is: every file forced in, no line-ending or attribute conversion, no packing."""
    git(repo, "init", "-q")
    info = repo / ".git" / "info"
    info.mkdir(parents=True, exist_ok=True)
    (info / "attributes").write_text("* -text -eol -filter\n", encoding="utf-8")
    settings = (
        ("core.autocrlf", "false"), ("core.safecrlf", "false"), ("core.quotepath", "false"), ("core.precomposeunicode", "true"),
        ("gc.auto", "0"), ("gc.autoDetach", "false"), ("maintenance.auto", "false"),
    )  # fmt: skip
    for key, value in settings:
        git(repo, "config", key, value)
    git(repo, "add", "-A", "-f", ".")
    git(repo, "commit", "-q", "--no-verify", "--no-gpg-sign", "-m", "pristine")
    if git_status(repo):
        raise RuntimeError("the checkout is not clean right after its first commit")


def git_status(repo: Path) -> list[tuple[str, str]]:
    """``(status, path)`` for every changed, deleted or untracked file; tool folders left out."""
    raw = git_bytes(repo, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--no-renames")
    if raw is None:
        raise RuntimeError("git status failed")
    found = []
    for entry in raw.decode("utf-8", errors="replace").split("\0"):
        if len(entry) < 4:
            continue
        code, path = entry[:2], entry[3:]
        if not has_artifact_part(path):
            found.append((code.strip() or "??", path))
    return found


def restore_protected(repo: Path, test_dirs: tuple[str, ...] | list[str]) -> list[str]:
    """Put back what a test run changed among the protected files (everything outside the test folders,
    and the protected names inside them): committed files from git, new files removed. Only test runs
    can change these (the tools write test modules only), so the next call starts from the buggy commit."""
    restored = []
    for code, path in git_status(repo):
        if not is_protected(path, test_dirs):
            continue
        target = repo / path
        if code == "??":
            if target.is_symlink() or target.is_file():
                target.unlink()
        else:
            git(repo, "checkout", "HEAD", "--", path)
        restored.append(path)
    return sorted(restored)


def pristine_bytes(repo: Path, path: str) -> bytes | None:
    """The file as committed, or None when the commit has no such file."""
    return git_bytes(repo, "show", f"HEAD:{path}")


# ----- The environment -----


def lock_text(instance: Instance) -> str:
    platform = pythons.platform_key()
    digest = instance.env.locks.get(platform)
    text = catalog.lock_texts().get(digest) if digest else None
    if text is None:
        raise RuntimeError(f"{instance.id}'s environment has no lock for {platform}")
    if sha256_bytes(text.encode("utf-8")) != digest:
        raise RuntimeError(f"{instance.id}'s environment lock for {platform} does not match its digest")
    return text


def build_venv(layout: Layout, instance: Instance, timings: dict) -> str:
    """The instance's CPython, a virtual environment on it and the hashed lock installed: returns the exact Python version."""
    started = time.perf_counter()
    python, version = pythons.python_for(instance.env.python, layout.base)
    timings["python_s"] = round(time.perf_counter() - started, 1)
    started = time.perf_counter()
    if layout.venv.exists():
        shutil.rmtree(layout.venv)
    env = clean_env(layout.home, network=True)
    uv_venv(layout.venv, python, env=env)
    text = lock_text(instance)
    layout.lock.write_text(text, encoding="utf-8")
    if text.strip():
        uv_pip_install(layout.venv, layout.lock, env=env, timeout=150)
    timings["install_s"] = round(time.perf_counter() - started, 1)
    return version


def finish_venv(layout: Layout, instance: Instance) -> None:
    """The repository's source folders on the environment's path, the runners inside it, a check
    that it imports, and the marker that says which checkout it serves."""
    env = clean_env(layout.home, path_dirs=[layout.venv / "bin"])
    site = site_packages(layout.venv, env=env)
    entries = "".join(f"{(layout.repo / entry).resolve()}\n" for entry in instance.env.path_entries)
    (site / "nanoagent_instance.pth").write_text(entries, encoding="utf-8")
    for runner in ("nanoagent_pytest_json.py", "nanoagent_django_runner.py"):
        shutil.copyfile(RUNNERS_DIR / runner, layout.venv / runner)
    check = run([venv_python(layout.venv), "-c", f"import {instance.env.import_check}"], cwd=layout.repo, env=env, timeout=60)
    if check.exit_code:
        text = scrub(
            check.output,
            *((str(path), name) for path, name in ((layout.repo.resolve(), "repo"), (layout.repo, "repo"), (layout.base.resolve(), "<scratch>"), (layout.base, "<scratch>"))),
        )
        shown = text if len(text) <= 900 else f"{text[:300]} ... {text[-600:]}"  # where the import started, and how it failed
        raise RuntimeError(f"the repository does not import once set up: {shown}")
    marker = {"instance": instance.id, "lock_sha256": sha256_bytes(lock_text(instance).encode()), "repo": str(layout.repo.resolve())}
    (layout.venv / VENV_MARKER).write_text(json.dumps(marker), encoding="utf-8")


# ----- What start_instance shows the agent -----

WORD = re.compile(r"[A-Za-z][A-Za-z0-9]+")
STOP_WORDS = frozenset(
    ["the", "and", "for", "with", "that", "this", "from", "into", "when", "then", "than", "are", "was", "were", "not", "but", "can", "could", "should", "would", "also", "have", "has", "had", "does", "did", "which", "while", "where", "what", "who", "how", "why", "any", "all", "some", "each", "other", "such", "only", "more", "most", "very", "just", "like", "get", "got", "set", "use", "used", "using", "python", "error", "exception", "issue", "bug", "fix", "fixed", "problem", "expected", "actual", "behaviour", "behavior", "version", "versions", "code", "file", "files", "line", "lines", "test", "tests", "testing", "describe", "reproduce", "reproduces", "example", "output", "input", "result", "results", "value", "values", "return", "returns", "returned", "raise", "raises", "raised", "call", "calls", "called", "run", "runs", "running", "import", "imports"]
)  # fmt: skip
# Names the report writes as code: `name`, name( or a dotted.name.
CODE_NAME = re.compile(r"`([A-Za-z_][A-Za-z0-9_.]*)(?:\(\))?`|\b([A-Za-z_][A-Za-z0-9_]{2,})\(|\b([A-Za-z_][A-Za-z0-9_]*\.[A-Za-z_][A-Za-z0-9_.]*)")
BUILTIN_NAMES = frozenset(
    ["print", "len", "str", "int", "float", "list", "dict", "set", "tuple", "type", "range", "repr", "open", "isinstance", "getattr", "setattr", "super", "object", "self", "cls", "none", "true", "false", "assert", "lambda", "return", "import"]
)  # fmt: skip
MAX_SCAN_FILES = 8000
SCAN_SECONDS = 6.0


def tokens(text: str) -> set[str]:
    """The words of ``text`` in lower case, camelCase and snake_case split, 3 letters or more."""
    found: set[str] = set()
    for word in WORD.findall(text.replace("_", " ")):
        for part in re.findall(r"[A-Z]+(?![a-z])|[A-Z]?[a-z0-9]+", word):
            if len(part) >= 3:
                found.add(part.lower())
    return found


def related_tests(repo: Path, test_dirs: tuple[str, ...], issue: str, *, most: int = MAX_RELATED) -> list[str]:
    """Existing test modules whose path words match words of the report: cheap name matching, no contents."""
    words = {word for word in tokens(issue) if word not in STOP_WORDS}
    scored: list[tuple[int, int, str]] = []
    for folder in test_dirs:
        base = repo / folder
        if not base.is_dir():
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = sorted(name for name in dirnames if name not in ARTIFACT_PARTS)
            for name in filenames:
                if not TEST_FILE_NAME.fullmatch(name) or name in PROTECTED_BASENAMES:
                    continue
                path = (Path(dirpath) / name).relative_to(repo).as_posix()
                parts = tokens(path.removesuffix(".py").replace("/", " ")) - {"test", "tests", "testing"}
                # Longer matching words weigh more: "blueprints" says more than "cli".
                score = sum(len(word) for word in words if any(word == part or (len(word) >= 4 and (word in part or part in word)) for part in parts))
                if score:
                    scored.append((-score, len(path), path))
    return [path for _, _, path in sorted(scored)[:most]]


def code_names(issue: str) -> list[str]:
    """The names the report writes as code, in order of appearance: the last part of dotted names."""
    found: list[str] = []
    for match in CODE_NAME.finditer(issue):
        name = next(group for group in match.groups() if group)
        last = name.rstrip(".").split(".")[-1]
        if len(last) >= 3 and last.lower() not in BUILTIN_NAMES and last.lower() not in STOP_WORDS and last not in found:
            found.append(last)
    return found[:20]


def definitions(repo: Path, test_dirs: tuple[str, ...], issue: str, *, most: int = MAX_DEFINITIONS) -> list[str]:
    """Where the source (outside the test folders) defines the names the report mentions, as ``path:line: line``."""
    names = code_names(issue)
    if not names:
        return []
    pattern = re.compile(r"^\s*(?:async\s+)?(?:def|class)\s+(" + "|".join(re.escape(name) for name in names) + r")\b")
    hits: dict[str, list[str]] = {name: [] for name in names}
    started = time.perf_counter()
    scanned = 0
    for dirpath, dirnames, filenames in os.walk(repo):
        dirnames[:] = sorted(name for name in dirnames if name not in ARTIFACT_PARTS)
        for filename in sorted(filenames):
            if not filename.endswith(".py"):
                continue
            path = Path(dirpath) / filename
            rel = path.relative_to(repo).as_posix()
            if is_protected(rel, test_dirs) is False:
                continue  # a test file
            scanned += 1
            if scanned > MAX_SCAN_FILES or time.perf_counter() - started > SCAN_SECONDS:
                break
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            for number, line in enumerate(text.splitlines(), 1):
                match = pattern.match(line)
                if match and len(hits[match.group(1)]) < 2:
                    hits[match.group(1)].append(f"{rel}:{number}: {line.strip()[:LINE_WIDTH - len(rel) - 10]}")
    found: list[str] = []
    for name in names:  # report order first, then at most two places each
        for hit in hits[name]:
            if len(found) < most:
                found.append(hit)
    return found


def related_head(repo: Path, related: list[str]) -> str:
    if not related:
        return ""
    try:
        lines = (repo / related[0]).read_text(encoding="utf-8", errors="replace").splitlines()[:HEAD_LINES]
    except OSError:
        return ""
    return f"{related[0]}:\n" + "\n".join(line[:LINE_WIDTH] for line in lines)


def trimmed_issue(text: str) -> str:
    text = text.strip()
    if len(text) <= ISSUE_LIMIT:
        return text
    return text[:ISSUE_LIMIT].rstrip() + f"\n\n[... cut here: {len(text) - ISSUE_LIMIT} more characters are in issue.md]"


def run_hint(instance: Instance) -> str:
    where = ", ".join(instance.test_dirs)
    if instance.framework == "django":
        return (
            "Tests run through Django's tests/runtests.py with --settings=test_sqlite. Name them as files or "
            "methods relative to the repository root: tests/<app>/test_x.py or "
            "tests/<app>/test_x.py::TestClass::test_name. New tests are methods of a django.test "
            f"SimpleTestCase/TestCase class in a test*.py file of an existing app folder under {where}."
        )
    return (
        "Tests run with pytest. Name them as files or node ids relative to the repository root: "
        f"{instance.test_dirs[0]}/test_x.py or {instance.test_dirs[0]}/test_x.py::TestClass::test_name. "
        f"New tests go in a test*.py file under {where}."
    )


def start_output(instance: Instance, layout: Layout, *, complete: bool, python: str, issue: str, next_step: str = "") -> StartOutput:
    top_level: list[str] = []
    related: list[str] = []
    found: list[str] = []
    head = ""
    if complete:
        top_level = sorted(path.name + ("/" if path.is_dir() else "") for path in layout.repo.iterdir() if path.name not in ARTIFACT_PARTS)
        related = related_tests(layout.repo, instance.test_dirs, issue)
        found = definitions(layout.repo, instance.test_dirs, issue)
        head = related_head(layout.repo, related)
    return StartOutput(
        root=f"{TASK_DIR}/{instance.id}",
        instance=instance.id,
        repo=instance.repo,
        base_commit=instance.base_commit,
        framework=instance.framework,
        python=python,
        environment=instance.env.id,
        issue=trimmed_issue(issue) if issue else "",
        test_dirs=list(instance.test_dirs),
        run_hint=run_hint(instance),
        top_level=top_level[:MAX_TOP_LEVEL],
        definitions=found,
        related_tests=related,
        related_head=head,
        fit=instance.fit,
        fit_note=instance.fit_note,
        complete=complete,
        next=next_step,
    )


# ----- Set-up, in the background of this process -----


@dataclass
class Setup:
    instance: Instance
    layout: Layout
    token: str
    started: float
    done: threading.Event = field(default_factory=threading.Event)
    error: BaseException | None = None
    output: StartOutput | None = None
    timings: dict = field(default_factory=dict)


SETUPS: dict[tuple[str, str], Setup] = {}
FIXES: dict[str, upstream.Fix] = {}  # each judged instance's upstream fix, in this process's memory only
LOCK = threading.Lock()


def workspace_key(workspace: Path) -> str:
    return str(workspace.resolve())


def clear_stale(layout: Layout) -> None:
    """A run starts clean: no judgement, copies or set-up record of an earlier run stay in the workspace."""
    for name in STALE:
        (layout.judge_dir / name).unlink(missing_ok=True)
    for folder in (layout.pristine, layout.reproduction, layout.judge_dir / "saved"):
        shutil.rmtree(folder, ignore_errors=True)
    layout.issue_file.unlink(missing_ok=True)


def source_stage(job: Setup) -> None:
    """The archive, its digests and the git baseline (the bug report comes from the bundle)."""
    instance, layout, timings = job.instance, job.layout, job.timings
    started = time.perf_counter()
    data = upstream.tarball(instance.tarball_url, timeout=90.0, max_bytes=MAX_ARCHIVE_BYTES)
    timings["download_s"] = round(time.perf_counter() - started, 1)
    started = time.perf_counter()
    extract(data, layout.repo)
    del data
    post_setup(layout.repo, instance.env.post_setup)
    _, tracked_sha, protected_sha = digests(layout.repo, instance.test_dirs)
    if tracked_sha != instance.tracked_list_sha256 or protected_sha != instance.protected_tree_sha256:
        raise RuntimeError("the archive GitHub served differs from the checkout this plugin validated")
    init_git(layout.repo)
    timings["extract_git_s"] = round(time.perf_counter() - started, 1)


def run_setup(job: Setup) -> None:
    instance, layout = job.instance, job.layout
    try:
        issue = catalog.issue_text(instance)  # the bundled bug report, checked before anything is fetched
        if layout.scratch.exists():
            shutil.rmtree(layout.scratch)
        layout.scratch.mkdir(parents=True)
        layout.root.mkdir(parents=True, exist_ok=True)
        clear_stale(layout)
        results: dict = {}
        errors: list[BaseException] = []

        def worker(name: str, function) -> None:
            try:
                results[name] = function()
            except BaseException as error:  # noqa: BLE001 - reported by the call that waits for set-up
                errors.append(error)

        threads = [
            threading.Thread(target=worker, args=("source", lambda: source_stage(job)), daemon=True),
            threading.Thread(target=worker, args=("python", lambda: build_venv(layout, instance, job.timings)), daemon=True),
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        if errors:
            raise errors[0]
        started = time.perf_counter()
        finish_venv(layout, instance)
        job.timings["finish_s"] = round(time.perf_counter() - started, 1)
        layout.issue_file.write_text(issue.strip() + "\n", encoding="utf-8")
        output = start_output(instance, layout, complete=True, python=results["python"], issue=issue)
        layout.judge_dir.mkdir(parents=True, exist_ok=True)
        job.timings["setup_s"] = round(time.perf_counter() - job.started, 1)
        record = {
            "instance": instance.id,
            "setup_token": job.token,
            "python": results["python"],
            "platform": pythons.platform_key(),
            "timings": job.timings,
        }
        layout.ready.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        job.output = output
    except BaseException as error:  # noqa: BLE001
        job.error = error
    finally:
        job.done.set()


def start_instance(given: InstanceInput, workspace: Path) -> StartOutput:
    """Set the instance up for this run (see the module docstring); waits up to the call's budget."""
    called = time.perf_counter()
    instance = catalog.load(given.instance)
    layout = layout_of(workspace, instance.id)
    key = (workspace_key(workspace), instance.id)
    with LOCK:
        others = [other for other in SETUPS if other[0] == key[0] and other[1] != instance.id]
        if others:
            raise RuntimeError(f"this run already set up {others[0][1]}: a task works on one instance")
        job = SETUPS.get(key)
        if job is None or job.error is not None:
            tidy_scratch(layout.base)
            job = Setup(instance=instance, layout=layout, token=secrets.token_hex(16), started=time.perf_counter())
            SETUPS[key] = job
            threading.Thread(target=run_setup, args=(job,), daemon=True).start()
    job.done.wait(timeout=max(1.0, BUDGET - (time.perf_counter() - called)))
    if job.error is not None:
        reason = scrub(str(job.error), (str(layout.base), "<scratch>"))
        retry = " (a passing outage: call start_instance again to retry)" if reason.startswith("could not fetch") else ""
        raise RuntimeError(f"set-up failed: {reason}{retry}") from None
    if job.output is not None:
        return job.output
    waited = round(time.perf_counter() - job.started)
    return start_output(
        instance,
        layout,
        complete=False,
        python=instance.env.python,
        issue="",
        next_step=f"Set-up is still running ({waited} s so far): call start_instance again with the same instance to continue.",
    )


def current(workspace: Path) -> tuple[Instance, Layout, Setup]:
    """The one instance set up in this run, where its files are, and its set-up."""
    with LOCK:
        jobs = [job for (where, _), job in SETUPS.items() if where == workspace_key(workspace)]
    if not jobs:
        raise RuntimeError("no instance is set up in this run: call start_instance first (set-up is per run)")
    job = jobs[0]
    if not job.done.is_set():
        raise RuntimeError("set-up is still running: call start_instance again to wait for it")
    if job.error is not None or job.output is None:
        raise RuntimeError("set-up failed: call start_instance again")
    return job.instance, job.layout, job


def fix_of(instance: Instance, *, deadline: float | None = None) -> upstream.Fix:
    """The upstream fix the judge applies: fetched on first use (the dataset server, else the pull
    request's diff where the build proved it equal) before ``deadline``, checked against its digest,
    and kept in this process's memory only, never in the workspace."""
    found = FIXES.get(instance.id)
    if found is None:
        found = upstream.fix(
            instance.id,
            row=instance.row,
            fix_sha256=instance.fix_sha256,
            repo=instance.repo,
            number=instance.pull_number,
            files=instance.fix_files,
            fallback=instance.fix_fallback,
            deadline=deadline,
        )
        FIXES[instance.id] = found
    return found


# ----- The reference -----


def judge_key(fix_sha256: str) -> str:
    """What signs a judgement: derived from the fix's digest. Tamper evidence, not a secret: the fix is public."""
    return hashlib.sha256(KEY_SALT + fix_sha256.encode("ascii")).hexdigest()


def pin_instance(given: InstanceInput, workspace: Path) -> PinOutput:
    """Pin what the verifier holds the judgement to: the catalog's digests of the instance (set-up
    refuses a bundled bug report, and the judge a fetched fix, unless they match), where the fix may
    come from, the judge's key, the limits, and the digest of any judgement the workspace already held."""
    instance = catalog.load(given.instance)
    prior = workspace / TASK_DIR / instance.id / JUDGE_DIR / JUDGEMENT
    return PinOutput(
        instance=instance.id,
        repo=instance.repo,
        base_commit=instance.base_commit,
        dataset_revision=catalog.catalog()["dataset"].get("revision", ""),
        issue_sha256=instance.issue_sha256,
        fix_sha256=instance.fix_sha256,
        fix_sources=instance.fix_sources,
        judge_key=judge_key(instance.fix_sha256),
        tracked_list_sha256=instance.tracked_list_sha256,
        protected_tree_sha256=instance.protected_tree_sha256,
        test_dirs=list(instance.test_dirs),
        fix_files=list(instance.fix_files),
        max_new_tests=instance.max_new_tests,
        max_added_lines=instance.max_added_lines,
        max_changed_files=instance.max_changed_files,
        python=instance.env.python,
        environment=instance.env.id,
        fit=instance.fit,
        prior_judgement_sha256=sha256_file(prior) if prior.is_file() else "",
    )
