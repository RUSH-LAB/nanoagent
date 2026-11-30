"""Checks shared by the tool verifiers: results, path rules, hashing and where the task's files are.
Pure functions of their arguments and the files in the workspace; the same rules the tools enforce."""

import hashlib
import json
import re
from pathlib import Path, PurePosixPath

TASK_DIR = "issue-repro"
JUDGE_DIR = ".judge"
JUDGEMENT = "judgement.json"
READY = "ready.json"
DIFF = "tests.diff"
REPRODUCTION = "reproduction"
PRISTINE = "pristine"
ISSUE_FILE = "issue.md"
# Files that may never change wherever they sit, test folders included.
PROTECTED_BASENAMES = frozenset(
    {"conftest.py", "__init__.py", "runtests.py", "test_sqlite.py", "pytest.ini", "tox.ini", "setup.cfg", "setup.py", "pyproject.toml"}
)
TEST_FILE_NAME = re.compile(r"^(?:test[^/]*|tests)\.py$")
ARTIFACT_PARTS = frozenset(
    {".git", ".venv", "__pycache__", ".pytest_cache", ".hypothesis", ".mypy_cache", ".ruff_cache", ".DS_Store", JUDGE_DIR}
)
SHA256 = re.compile(r"^[0-9a-f]{64}$")
TOKEN = re.compile(r"^[0-9a-f]{32}$")
TARGET = re.compile(r"^[^\s:\-][^\s:]*\.py(?:::[^:\n]+)*$")
OUTCOMES = frozenset({"passed", "failed", "error", "skipped", "xfailed", "xpassed"})
FITS = frozenset({"hosted", "local"})


def result(valid, message, *, score=None, **details):
    return {
        "valid": valid,
        "score": float(valid) if score is None else score,
        "message": message,
        "details": details,
    }


def path_problem(path):
    """Why ``path`` is not a plain relative posix path inside the repository, or None."""
    if not isinstance(path, str) or not path.strip():
        return "path is empty"
    if "\0" in path or "\\" in path:
        return "path holds a NUL byte or a backslash"
    pure = PurePosixPath(path)
    if pure.is_absolute() or ".." in pure.parts:
        return "paths are relative to the repository root and may not use '..'"
    if any(part in ARTIFACT_PARTS for part in pure.parts):
        return "the path is inside a tool folder"
    return None


def is_under(path, folders):
    return any(path == folder or path.startswith(folder.rstrip("/") + "/") for folder in folders)


def is_protected(path, test_dirs):
    return not is_under(path, test_dirs) or PurePosixPath(path).name in PROTECTED_BASENAMES


def is_test_file_name(name):
    return bool(TEST_FILE_NAME.fullmatch(name)) and name not in PROTECTED_BASENAMES


def test_path_problem(path, test_dirs, globs=()):
    """Why ``path`` may not be a test file the agent writes, or None (``test_dirs`` None: unknown here)."""
    problem = path_problem(path)
    if problem:
        return problem
    name = PurePosixPath(path).name
    if name in PROTECTED_BASENAMES:
        return f"{name} may not be written: only test modules may change"
    if not name.endswith(".py") or not (is_test_file_name(name) or matches_glob(path, tuple(globs))):
        return "a test file is named test*.py or tests.py" + (f" or matches {', '.join(globs)}" if globs else "")
    if test_dirs is not None and not is_under(path, test_dirs):
        return "the test is outside the test folders"
    return None


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def task_root(workspace, instance_id):
    return Path(workspace) / TASK_DIR / instance_id


def judge_dir(workspace, instance_id):
    return task_root(workspace, instance_id) / JUDGE_DIR


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def canonical(record):
    return json.dumps(record, sort_keys=True, separators=(",", ":"))


def signature(record, key):
    """What the judge signs a judgement with: sha256 of the key and the canonical record."""
    return hashlib.sha256(f"{key}\n{canonical(record)}".encode()).hexdigest()


def files_under(folder):
    """Every file under ``folder`` as posix paths relative to it."""
    found = []
    if not folder.is_dir():
        return found
    pending = [folder]
    while pending:
        current = pending.pop()
        for path in current.iterdir():
            if path.is_dir() and not path.is_symlink():
                pending.append(path)
            elif path.is_file():
                found.append(path.relative_to(folder).as_posix())
    return sorted(found)


def glob_regex(pattern):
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


def matches_glob(path, globs):
    return any(re.fullmatch(glob_regex(glob), path) for glob in globs)
