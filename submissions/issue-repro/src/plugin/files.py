"""Looking at the repository and writing tests into it: list_files, read_file, search, write_test.
Every path is relative to the repository root of the instance set up in this run."""

from __future__ import annotations

import fnmatch
import os
import re
import time
from pathlib import Path

from contract import (
    Entry,
    Hit,
    ListFilesInput,
    ListFilesOutput,
    ReadFileInput,
    ReadFileOutput,
    SearchInput,
    SearchOutput,
    WriteMode,
    WriteTestInput,
    WriteTestOutput,
)
from plugin.common import ARTIFACT_PARTS, PROTECTED_BASENAMES, confine, is_test_file, is_under
from plugin.pyast import collect_test_ids
from plugin.repo import current, pristine_bytes, restore_protected
from plugin.testing import RUN_TIMEOUT, run_suite, summarize, uncollected

MAX_ENTRIES = 500
MAX_LINES = 200
MAX_HITS = 50
MAX_TOTAL_HITS = 1000
MAX_READ_BYTES = 4 << 20
MAX_SEARCH_FILE = 1 << 20
MAX_SEARCH_FILES = 30000
SEARCH_SECONDS = 20.0
MAX_TEST_BYTES = 64 * 1024
MAX_READ_OUTPUT = 8 * 1024  # bytes of content one read returns
LINE_WIDTH = 200


def list_files(given: ListFilesInput, workspace: Path) -> ListFilesOutput:
    _, layout, _ = current(workspace)
    repo = layout.repo
    if not 1 <= given.max_entries <= MAX_ENTRIES:
        raise ValueError(f"max_entries must be 1 to {MAX_ENTRIES}")
    rel = given.path.strip().strip("/")
    folder = confine(repo, rel) if rel else repo
    if not folder.is_dir():
        raise FileNotFoundError(f"no such folder: {given.path!r}")
    entries = []
    for path in sorted(folder.iterdir(), key=lambda item: (not item.is_dir(), item.name)):
        if path.name in ARTIFACT_PARTS:
            continue
        if path.is_dir():
            count = sum(1 for child in path.iterdir() if child.name not in ARTIFACT_PARTS)
            entries.append(Entry(name=path.name + "/", kind="dir", size=count))
        elif path.is_file():
            entries.append(Entry(name=path.name, kind="file", size=path.stat().st_size))
    return ListFilesOutput(
        path=rel, entries=entries[: given.max_entries], total=len(entries), truncated=len(entries) > given.max_entries
    )


def read_file(given: ReadFileInput, workspace: Path) -> ReadFileOutput:
    _, layout, _ = current(workspace)
    path = confine(layout.repo, given.path)
    if not path.is_file():
        raise FileNotFoundError(f"no such file: {given.path!r}")
    if given.start_line < 1:
        raise ValueError("start_line counts from 1")
    if not 1 <= given.max_lines <= MAX_LINES:
        raise ValueError(f"max_lines must be 1 to {MAX_LINES}")
    if path.stat().st_size > MAX_READ_BYTES:
        raise ValueError("the file is larger than 4 MB; search it instead")
    lines = path.read_bytes().decode("utf-8", errors="replace").splitlines()
    start = given.start_line
    chosen: list[str] = []
    size = 0
    for line in lines[start - 1 : start - 1 + given.max_lines]:
        cut = line[:LINE_WIDTH]
        size += len(cut.encode("utf-8")) + 1
        if size > MAX_READ_OUTPUT and chosen:
            break
        chosen.append(cut)
    end = start - 1 + len(chosen)
    return ReadFileOutput(
        path=given.path,
        start_line=start,
        end_line=end,
        total_lines=len(lines),
        content="\n".join(chosen),
        truncated=end < len(lines),
    )


def search(given: SearchInput, workspace: Path) -> SearchOutput:
    _, layout, _ = current(workspace)
    repo = layout.repo
    if not given.pattern or len(given.pattern) > 300:
        raise ValueError("pattern must be 1 to 300 characters")
    if not 1 <= given.max_hits <= MAX_HITS:
        raise ValueError(f"max_hits must be 1 to {MAX_HITS}")
    try:
        regex = re.compile(given.pattern)
    except re.error as error:
        raise ValueError(f"pattern is not a valid regular expression: {error}") from None
    glob = given.glob.strip().strip("/") or "*"
    if ".." in glob.split("/") or "\0" in glob:
        raise ValueError("glob may not use '..'")
    hits: list[Hit] = []
    total = 0
    scanned = 0
    started = time.perf_counter()
    truncated = False
    for dirpath, dirnames, filenames in os.walk(repo):
        dirnames[:] = sorted(name for name in dirnames if name not in ARTIFACT_PARTS)
        folder = Path(dirpath)
        for name in sorted(filenames):
            rel = (folder / name).relative_to(repo).as_posix()
            if name in ARTIFACT_PARTS or not fnmatch.fnmatchcase(rel, glob):
                continue
            scanned += 1
            if scanned > MAX_SEARCH_FILES or time.perf_counter() - started > SEARCH_SECONDS:
                truncated = True
                break
            path = folder / name
            try:
                if path.stat().st_size > MAX_SEARCH_FILE:
                    continue
                text = path.read_bytes().decode("utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            for number, line in enumerate(text.splitlines(), 1):
                if regex.search(line):
                    total += 1
                    if len(hits) < given.max_hits:
                        hits.append(Hit(path=rel, line=number, text=line.strip()[:LINE_WIDTH]))
                    if total >= MAX_TOTAL_HITS:
                        truncated = True
                        break
            if truncated:
                break
        if truncated:
            break
    return SearchOutput(pattern=given.pattern, hits=hits, total=total, truncated=truncated or total > len(hits))


def test_path_problem(path: str, test_dirs: tuple[str, ...], globs: tuple[str, ...] = ()) -> str | None:
    """Why ``path`` may not be written as a test, or None."""
    name = path.rsplit("/", 1)[-1]
    if not path.endswith(".py"):
        return "a test file is a .py file"
    if name in PROTECTED_BASENAMES:
        return f"{name} may not be written: only test modules may change"
    if not is_test_file(path, globs):
        return "a test file is named test*.py or tests.py" + (f" or matches {', '.join(globs)}" if globs else "")
    if not is_under(path, test_dirs):
        return f"tests go inside the test folders: {', '.join(test_dirs)}"
    return None


def new_tests_in(repo: Path, rel: str) -> list[str]:
    """The test ids ``rel`` has now and its committed version lacked."""
    now = collect_test_ids(rel, (repo / rel).read_bytes().decode("utf-8", errors="replace")) if (repo / rel).is_file() else set()
    old = pristine_bytes(repo, rel)
    before = collect_test_ids(rel, old.decode("utf-8", errors="replace")) if old is not None else set()
    return sorted(now - before)


def write_test(given: WriteTestInput, workspace: Path) -> WriteTestOutput:
    started = time.perf_counter()
    instance, layout, _ = current(workspace)
    repo = layout.repo
    rel = given.path.strip().strip("/")
    path = confine(repo, rel)
    problem = test_path_problem(rel, instance.test_dirs, instance.env.test_globs)
    if problem:
        raise ValueError(problem)
    data = given.content.encode("utf-8")
    if "\0" in given.content:
        raise ValueError("content may not hold a NUL byte")
    if len(data) > MAX_TEST_BYTES:
        raise ValueError("content is over 64 KB: keep the test small")
    if not path.parent.is_dir():
        raise ValueError("the folder does not exist: tests go in an existing test folder")
    exists = path.exists()
    if exists and not path.is_file():
        raise ValueError(f"{rel!r} is not a file")
    if given.mode is WriteMode.CREATE:
        if exists:
            raise FileExistsError(f"{rel!r} exists: append to it or replace it")
        path.write_bytes(data)
    elif given.mode is WriteMode.APPEND:
        if not exists:
            raise FileNotFoundError(f"{rel!r} does not exist: create it")
        current_bytes = path.read_bytes()
        joint = b"" if not current_bytes or current_bytes.endswith(b"\n") else b"\n"
        path.write_bytes(current_bytes + joint + data)
    else:
        path.write_bytes(data)
    tests = new_tests_in(repo, rel)
    ran, missing = None, []
    if given.run:
        targets = tests or [rel]
        timeout = max(10.0, min(RUN_TIMEOUT, 140.0 - (time.perf_counter() - started)))
        found = run_suite(instance, layout, targets, timeout=timeout, tail=30, label="write")
        # A test may not change the code: what the run changed outside the test folders goes back now.
        ran = summarize(instance, layout, targets, found, restore_protected(repo, instance.test_dirs))
        record = {"outcomes": found.outcomes, "collection_errors": found.collection_errors, "recorded": found.recorded, "timed_out": found.timed_out}
        missing = uncollected(tests, record)
    return WriteTestOutput(path=rel, bytes=path.stat().st_size, created=not exists, tests=tests, run=ran, not_collected=missing)
