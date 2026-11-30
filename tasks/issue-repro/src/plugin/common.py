"""What every tool shares: path confinement, subprocesses in a clean environment, hashing, and
the uv calls that build an instance's virtual environment. No tool output ever carries an
absolute path of the plugin folder: :func:`scrub` replaces it."""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

PACKAGE_DIR = Path(__file__).resolve().parent  # src/plugin
PLUGIN_ROOT = PACKAGE_DIR.parents[1]
RUNNERS_DIR = PACKAGE_DIR / "runners"
# The task root inside the workspace: issue-repro/<instance>/ holds issue.md, reproduction/ and .judge/;
# the checkout and its environment live in the scratch folder (see plugin.repo.Layout).
TASK_DIR = "issue-repro"
JUDGE_DIR = ".judge"
# Files that may never change wherever they sit, test folders included: test configuration,
# package markers and Django's own runner and settings.
PROTECTED_BASENAMES = frozenset(
    {"conftest.py", "__init__.py", "runtests.py", "test_sqlite.py", "pytest.ini", "tox.ini", "setup.cfg", "setup.py", "pyproject.toml"}
)
TEST_FILE_NAME = re.compile(r"^(?:test[^/]*|tests)\.py$")
# What tools and test runs create: never listed, searched, hashed or counted as a change.
ARTIFACT_PARTS = frozenset(
    {".git", ".venv", "__pycache__", ".pytest_cache", ".hypothesis", ".mypy_cache", ".ruff_cache", ".DS_Store", JUDGE_DIR}
)


def is_under(path: str, folders: Iterable[str]) -> bool:
    """Whether the posix path ``path`` is one of ``folders`` or inside one."""
    return any(path == folder or path.startswith(folder.rstrip("/") + "/") for folder in folders)


def is_test_file_name(name: str) -> bool:
    """``test*.py`` or ``tests.py``, and never a protected name (``test_sqlite.py`` is Django's settings)."""
    return bool(TEST_FILE_NAME.fullmatch(name)) and name not in PROTECTED_BASENAMES


def is_test_file(path: str, globs: Iterable[str] = ()) -> bool:
    """A test module: named test*.py or tests.py, or matching one of the repository's own test globs; never a protected name."""
    name = PurePosixPath(path).name
    if name in PROTECTED_BASENAMES or not name.endswith(".py"):
        return False
    return is_test_file_name(name) or matches_glob(path, tuple(globs))


def glob_regex(pattern: str) -> str:
    """A path glob as a regular expression: ``*`` within a folder, ``**/`` across folders, ``?`` one character."""
    out = []
    index = 0
    while index < len(pattern):
        if pattern.startswith("**/", index):
            out.append("(?:.*/)?")
            index += 3
        elif pattern[index] == "*":
            out.append("[^/]*")
            index += 1
        elif pattern[index] == "?":
            out.append("[^/]")
            index += 1
        else:
            out.append(re.escape(pattern[index]))
            index += 1
    return "".join(out)


def matches_glob(path: str, globs: tuple[str, ...]) -> bool:
    return any(re.fullmatch(glob_regex(glob), path) for glob in globs)


def is_protected(path: str, test_dirs: Iterable[str]) -> bool:
    """A protected path may not change: everything outside the test folders, and the protected names inside them."""
    return not is_under(path, test_dirs) or PurePosixPath(path).name in PROTECTED_BASENAMES


def has_artifact_part(path: str) -> bool:
    return any(part in ARTIFACT_PARTS for part in PurePosixPath(path).parts)


def confine(root: Path, rel: str) -> Path:
    """The file ``rel`` names inside ``root``: relative, without ``..``, NUL or a tool folder, and
    never resolving (through a symlink) outside ``root``. ``""`` and ``.`` are ``root`` itself."""
    if "\0" in rel:
        raise ValueError("a path may not hold a NUL byte")
    if rel.startswith("\\") or ":" in rel.split("/")[0] and len(rel) > 1 and rel[1] == ":":
        raise ValueError(f"not a relative posix path: {rel!r}")
    pure = PurePosixPath(rel)
    if pure.is_absolute() or ".." in pure.parts:
        raise ValueError(f"paths are relative to the repository root and may not use '..': {rel!r}")
    if has_artifact_part(rel):
        raise ValueError(f"{rel!r} is inside a tool folder, which no tool reads or writes")
    base = root.resolve()
    path = (base / pure).resolve()
    if path != base and not path.is_relative_to(base):
        raise ValueError(f"{rel!r} leaves the repository")
    return path


# ----- Hashing -----


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def tree_hash(root: Path, paths: Iterable[str]) -> str:
    """sha256 over the sorted lines ``<path>\\0<sha256 of the file>\\n``; a missing file hashes as ``missing``.
    The verifier recomputes this with pathlib and hashlib alone."""
    digest = hashlib.sha256()
    for path in sorted(set(paths)):
        file = root / path
        content = sha256_file(file) if file.is_file() else "missing"
        digest.update(f"{path}\0{content}\n".encode())
    return digest.hexdigest()


# ----- Subprocesses -----


@dataclass(frozen=True)
class RunResult:
    exit_code: int
    output: str  # the last lines of stdout and stderr together
    seconds: float
    timed_out: bool


LINE_WIDTH = 200  # the widest line any tool output carries


def tail_lines(text: str, lines: int | None, width: int = 400) -> str:
    """The last ``lines`` lines of ``text``, each cut to ``width`` characters; ``None`` keeps all of it as is."""
    if lines is None:
        return text
    kept = text.splitlines()[-lines:] if lines > 0 else []
    return "\n".join(line[:width] for line in kept)


def scrub(text: str, *replacements: tuple[str, str]) -> str:
    """``text`` without the plugin's absolute path, nor the pairs given (a workspace path and its short name)."""
    out = text.replace(str(PLUGIN_ROOT), "<plugin>")
    for before, after in replacements:
        if before:
            out = out.replace(before, after)
    return out


def run(
    command: Sequence[str],
    *,
    cwd: Path,
    env: dict[str, str],
    timeout: float,
    tail: int | None = 60,
    width: int = 400,
) -> RunResult:
    """Run ``command`` in its own session; on timeout kill the whole group and keep what it printed."""
    started = time.perf_counter()
    process = subprocess.Popen(
        [str(part) for part in command],
        cwd=str(cwd),
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    timed_out = False
    try:
        out, _ = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        out, _ = process.communicate()
    text = out.decode("utf-8", errors="replace")
    if timed_out:
        text += f"\n[killed after {timeout:.0f} s]"
    return RunResult(
        exit_code=process.returncode if not timed_out else -9,
        output=tail_lines(text, tail, width),
        seconds=round(time.perf_counter() - started, 2),
        timed_out=timed_out,
    )


PASS_THROUGH = ("SSL_CERT_FILE", "SSL_CERT_DIR", "REQUESTS_CA_BUNDLE")
NETWORK_PASS_THROUGH = (
    "HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy", "NO_PROXY", "no_proxy",
    "UV_CACHE_DIR", "UV_PYTHON_INSTALL_DIR", "UV_LINK_MODE", "UV_INDEX_URL", "UV_DEFAULT_INDEX", "UV_NATIVE_TLS",
)  # fmt: skip


def clean_env(home: Path, *, path_dirs: Sequence[Path] = (), network: bool = False, seed: int = 0) -> dict[str, str]:
    """A fixed environment for a subprocess: nothing inherited (no PYTHONPATH, no PYTEST_* and no
    UV_OFFLINE/UV_NO_SYNC), UTC, the hash seed ``seed``, no bytecode, no colour. ``network`` keeps the
    proxy and uv cache variables the host set, for the subprocesses that must reach the package index."""
    home.mkdir(parents=True, exist_ok=True)
    tmp = home / "tmp"
    tmp.mkdir(exist_ok=True)
    env = {
        "PATH": os.pathsep.join([*(str(path) for path in path_dirs), "/usr/local/bin", "/usr/bin", "/bin"]),
        "HOME": str(home),
        "TMPDIR": str(tmp),
        "LANG": "C.UTF-8",
        "LC_ALL": "C.UTF-8",
        "TZ": "UTC",
        "PYTHONHASHSEED": str(seed),
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONNOUSERSITE": "1",
        "PYTHONIOENCODING": "utf-8",
        "PYTHONUNBUFFERED": "1",
        "NO_COLOR": "1",
        "PY_COLORS": "0",
        "COLUMNS": "120",
        "UV_NO_PROGRESS": "1",
        "UV_PYTHON_DOWNLOADS": "never",
    }
    for name in PASS_THROUGH + (NETWORK_PASS_THROUGH if network else ()):
        if os.environ.get(name):
            env[name] = os.environ[name]
    if network and os.environ.get("HOME"):
        env["HOME"] = os.environ["HOME"]  # uv's cache lives under the plugin process's home
    return env


# ----- uv and the plugin's own interpreter -----


def find_uv() -> str:
    """The uv that launched this plugin (uv sets ``UV``), or the one on the host's PATH."""
    found = os.environ.get("UV") or shutil.which("uv")
    if not found:
        raise RuntimeError("uv is not available to this plugin")
    return found


def plugin_python() -> Path:
    """The interpreter this plugin runs on, outside its own virtual environment."""
    for candidate in (
        getattr(sys, "_base_executable", None),
        Path(sys.base_prefix) / "bin" / f"python{sys.version_info.major}.{sys.version_info.minor}",
        Path(sys.base_prefix) / "bin" / "python3",
    ):
        if candidate and Path(candidate).is_file():
            return Path(candidate)
    return Path(sys.executable)


def python_version() -> str:
    return "{}.{}.{}".format(*sys.version_info[:3])


def venv_python(venv: Path) -> Path:
    return venv / "bin" / "python"


def uv_venv(venv: Path, python: Path, *, env: dict[str, str], timeout: float = 60) -> None:
    result = run([find_uv(), "venv", "--quiet", "--python", str(python), str(venv)], cwd=venv.parent, env=env, timeout=timeout)
    if result.exit_code:
        raise RuntimeError(f"could not create the virtual environment: {scrub(result.output)}")


def uv_pip_install(venv: Path, lock: Path, *, env: dict[str, str], timeout: float = 120) -> None:
    """Install exactly the hashed pins in ``lock``: wheels only, no resolution, every file checked against its sha256."""
    command = [
        find_uv(), "pip", "install", "--quiet", "--python", str(venv_python(venv)), "--no-deps", "--only-binary", ":all:",
        "--require-hashes", "--requirement", str(lock),
    ]  # fmt: skip
    result = run(command, cwd=venv.parent, env=env, timeout=timeout)
    if result.exit_code:
        raise RuntimeError(f"could not install the pinned requirements: {scrub(result.output)}")


def site_packages(venv: Path, *, env: dict[str, str]) -> Path:
    result = run([venv_python(venv), "-c", "import sysconfig; print(sysconfig.get_paths()['purelib'])"], cwd=venv.parent, env=env, timeout=30)
    if result.exit_code:
        raise RuntimeError(f"the virtual environment does not run: {scrub(result.output)}")
    return Path(result.output.strip().splitlines()[-1])
