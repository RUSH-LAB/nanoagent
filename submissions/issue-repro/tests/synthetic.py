"""A synthetic instance for the offline tests: a tiny package with a bug, its fix as a patch, a
catalog that offers it with its bundled bug report, and a fake upstream serving its dataset row, its
pull request's diff and its archive, so that start_instance, the file tools, the judge and the
verifier run end to end without the network.
The instance's environment is a stand-in: a wrapper around this very interpreter, which has pytest."""

from __future__ import annotations

import difflib
import hashlib
import importlib
import io
import json
import shutil
import sys
import tarfile
import tempfile
import urllib.parse
from pathlib import Path

from slimconfig import build_output

from contract import InstanceInput, ReproductionOutput
from plugin import catalog, upstream
from plugin.common import RUNNERS_DIR, sha256_bytes

plugin_repo = importlib.import_module("plugin.repo")
verifier_catalog = importlib.import_module("verifier.catalog")

INSTANCE = "example__calc-1"
ENV_ID = "example/calc-1.0"
REPO = "example/calc"
BASE_COMMIT = "a" * 40
BUGGY = '"""A tiny calculator."""\n\n\ndef add(a, b):\n    return a - b  # the bug\n\n\ndef mul(a, b):\n    return a * b\n'
FIXED = BUGGY.replace("return a - b  # the bug", "return a + b")
TESTS = "from calc import add, mul\n\n\ndef test_mul():\n    assert mul(2, 3) == 6\n\n\ndef test_add_zero():\n    assert add(2, 0) == 2\n"
FILES = {
    "calc/__init__.py": BUGGY,
    "tests/__init__.py": "",
    "tests/test_calc.py": TESTS,
    "tests/conftest.py": "import sys\nsys.path.insert(0, '.')\n",
    "README.md": "# calc\n",
}
ISSUE = "calc.add() returns the difference\n\nCalling `add(2, 3)` gives -1 instead of 5.\n"
TASK = "reproduce-issue"


def gold_patch() -> str:
    lines = difflib.unified_diff(BUGGY.splitlines(keepends=True), FIXED.splitlines(keepends=True), fromfile="a/calc/__init__.py", tofile="b/calc/__init__.py")
    return "diff --git a/calc/__init__.py b/calc/__init__.py\n" + "".join(lines)


def pull_diff() -> str:
    """The pull request's diff as GitHub serves it: a changelog and a test beside the fix, with index lines."""
    head, body = gold_patch().split("\n", 1)
    return (
        "diff --git a/CHANGES.md b/CHANGES.md\nindex 1111111..2222222 100644\n--- a/CHANGES.md\n+++ b/CHANGES.md\n"
        "@@ -1 +1,2 @@\n # Changes\n+- add() adds\n"
        f"{head}\nindex 3333333..4444444 100644\n{body}"
        "diff --git a/tests/test_calc.py b/tests/test_calc.py\nindex 5555555..6666666 100644\n--- a/tests/test_calc.py\n"
        "+++ b/tests/test_calc.py\n@@ -1 +1 @@\n-from calc import add, mul\n+from calc import add, mul  # noqa\n"
    )


def tarball() -> bytes:
    """The repository at the buggy commit, as codeload serves it: one top folder."""
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as archive:
        for path, content in sorted(FILES.items()):
            data = content.encode("utf-8")
            info = tarfile.TarInfo(f"calc-{BASE_COMMIT}/{path}")
            info.size, info.mtime, info.mode = len(data), 0, 0o644
            archive.addfile(info, io.BytesIO(data))
    return buffer.getvalue()


def row(fix: str | None = None, issue: str | None = None) -> dict:
    return {
        "instance_id": INSTANCE, "repo": REPO, "base_commit": BASE_COMMIT, "patch": fix if fix is not None else gold_patch(),
        "test_patch": "", "problem_statement": issue if issue is not None else ISSUE, "version": "1.0",
    }  # fmt: skip


class FakeUpstream:
    """Answers the dataset server's rows API, GitHub's pull request diff and codeload for the synthetic instance."""

    def __init__(self) -> None:
        self.calls: list[str] = []
        self.failures = 0  # answer 503 this many times first
        self.row = row()
        self.offset = 0  # where the row sits
        self.dataset_down = False  # the dataset server answers 503 to everything
        self.github_down = False  # GitHub answers 503 to everything
        self.diff = pull_diff()

    def __call__(self, url: str, *, timeout: float, max_bytes: int, accept: str) -> upstream.Response:
        self.calls.append(url)
        if self.failures:
            self.failures -= 1
            return upstream.Response(503, {}, b"")
        if url.startswith("https://datasets-server.huggingface.co/rows"):
            if self.dataset_down:
                return upstream.Response(503, {}, b"")
            query = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
            offset, length = int(query["offset"][0]), int(query["length"][0])
            rows = [{"row_idx": self.offset, "row": self.row, "truncated_cells": []}] if offset <= self.offset < offset + length else []
            body = json.dumps({"rows": rows, "num_rows_total": 1}).encode()
            return upstream.Response(200, {"x-revision": "r" * 40}, body)
        if url == f"https://github.com/{REPO}/pull/1.diff":
            return upstream.Response(503, {}, b"") if self.github_down else upstream.Response(200, {}, self.diff.encode())
        if url == f"https://codeload.github.com/{REPO}/tar.gz/{BASE_COMMIT}":
            return upstream.Response(200, {}, tarball())
        return upstream.Response(404, {}, b"")

    def dataset_calls(self) -> int:
        return sum(1 for url in self.calls if url.startswith("https://datasets-server.huggingface.co/"))


def digests() -> tuple[str, str]:
    """The tracked-list and protected-tree hashes of the synthetic checkout, as the build pipeline records them."""
    scratch = Path(tempfile.mkdtemp(prefix="synthetic-digests-"))
    try:
        plugin_repo.extract(tarball(), scratch / "repo")
        _, tracked, protected = plugin_repo.digests(scratch / "repo", ("tests",))
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    return tracked, protected


def write_data(folder: Path, *, fit: str = "hosted", fallback: bool = True, issue: str = ISSUE) -> None:
    tracked, protected = digests()
    platforms = ("macos-arm64", "macos-x86_64", "linux-x86_64")
    entry = {
        "row": 0, "repo": REPO, "version": "1.0", "base_commit": BASE_COMMIT, "created_at": "2024-01-01T00:00:00Z",
        "title": "calc.add() returns the difference", "difficulty": "<15 min fix", "license": "MIT",
        "pull_request": f"https://github.com/{REPO}/pull/1", "issue_sha256": sha256_bytes(ISSUE.encode()),
        "fix_sha256": sha256_bytes(gold_patch().encode()), "fix_fallback": fallback, "test_patch_sha256": sha256_bytes(b""),
        "fix_files": ["calc/__init__.py"], "env": ENV_ID, "test_dirs": ["tests"], "upstream_test_files": [],
        "tracked_files": len(FILES), "tracked_list_sha256": tracked, "protected_tree_sha256": protected,
        "limits": {"max_new_tests": 5, "max_added_lines": 150, "max_changed_files": 2}, "timings": {},
        "fit": fit, "fit_note": "Fits a hosted run (a synthetic instance).", "validated": {},
    }  # fmt: skip
    data = {
        "version": 2,
        "dataset": {"hf_id": upstream.DATASET, "revision": "r" * 40, "license": "MIT"},
        "offered": {INSTANCE: entry},
        "rejected": {"example__calc-2": {"reason": "f2p_not_failing", "detail": "its upstream test does not fail on the buggy commit"}},
    }
    envs = {
        "envs": {
            ENV_ID: {
                "repo": REPO, "version": "1.0", "python": f"{sys.version_info.major}.{sys.version_info.minor}", "runner": "pytest",
                "path_entries": ["."], "post_setup": [], "pytest_args": [], "import_check": "calc", "test_globs": [],
                "locks": {platform: sha256_bytes(b"") for platform in platforms},
            }
        },
        "locks": {sha256_bytes(b""): ""},
    }  # fmt: skip
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "catalog.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    (folder / "envs.json").write_text(json.dumps(envs, indent=1), encoding="utf-8")
    (folder / "pythons.json").write_text("{}", encoding="utf-8")
    (folder / "issues.json").write_text(json.dumps({"dataset": upstream.DATASET, "revision": "r" * 40, "issues": {INSTANCE: issue}}), encoding="utf-8")


def fake_build_venv(layout, instance, timings) -> str:
    """A stand-in for the instance's environment: this interpreter (which has pytest) behind a wrapper."""
    venv = layout.venv
    if venv.exists():
        shutil.rmtree(venv)
    (venv / "bin").mkdir(parents=True)
    # A wrapper, not a symlink: a symlink would resolve to the base interpreter and lose this venv (and its pytest).
    python = venv / "bin" / "python"
    python.write_text(f'#!/bin/sh\nexec "{sys.executable}" "$@"\n', encoding="utf-8")
    python.chmod(0o755)
    timings["python_s"] = timings["install_s"] = 0.0
    return "{}.{}.{}".format(*sys.version_info[:3])


def fake_finish_venv(layout, instance) -> None:
    for runner in ("nanoagent_pytest_json.py", "nanoagent_django_runner.py"):
        shutil.copyfile(RUNNERS_DIR / runner, layout.venv / runner)


def install(tmp_path: Path, monkeypatch, *, fit: str = "hosted", fallback: bool = True, issue: str = ISSUE) -> tuple[Path, FakeUpstream]:
    """The synthetic catalog, the fake upstream and the stand-in environment, for one test."""
    data = tmp_path / "data"
    write_data(data, fit=fit, fallback=fallback, issue=issue)
    monkeypatch.setattr(catalog, "DATA_DIR", data)
    catalog.reset()
    monkeypatch.setattr(verifier_catalog, "CATALOG", data / "catalog.json")
    verifier_catalog.catalog.cache_clear()
    fake = FakeUpstream()
    monkeypatch.setattr(upstream, "OPENER", fake)
    monkeypatch.setattr(upstream, "RETRY_DELAYS", (0.0, 0.0, 0.0))
    monkeypatch.setattr(upstream, "FALLBACK_DELAYS", (0.0,))
    monkeypatch.setattr(plugin_repo, "SCRATCH_BASE", tmp_path / "scratch")
    monkeypatch.setattr(plugin_repo, "build_venv", fake_build_venv)
    monkeypatch.setattr(plugin_repo, "finish_venv", fake_finish_venv)
    monkeypatch.setattr(plugin_repo, "SETUPS", {})
    monkeypatch.setattr(plugin_repo, "FIXES", {})
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    return workspace, fake


def arguments(instance: str = INSTANCE) -> InstanceInput:
    return build_output({"instance": instance}, InstanceInput)


def make_instance(tmp_path: Path, monkeypatch, **options):
    """Install everything and set the instance up as start_instance does; returns (workspace, layout, reference)."""
    workspace, _ = install(tmp_path, monkeypatch, **options)
    reference = plugin_repo.pin_instance(arguments(), workspace)
    started = plugin_repo.start_instance(arguments(), workspace)
    assert started.complete, started
    return workspace, plugin_repo.layout_of(workspace, INSTANCE), reference


def submission(tests: list[str], files: list[str], claim: str = "test_add_sums asserts add(2, 3) == 5; the bug subtracts, so it fails.") -> ReproductionOutput:
    return build_output({"instance": INSTANCE, "tests": tests, "files": files, "claim": claim}, ReproductionOutput)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()
