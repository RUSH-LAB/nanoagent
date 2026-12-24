"""Fetching the fix: from the dataset row (retried, found when its row moved, refused when it differs),
else from the pull request's diff where the build proved it equal; a plain error when neither answers."""

from __future__ import annotations

from pathlib import Path

import pytest
from synthetic import INSTANCE, REPO, gold_patch, install, pull_diff, row

from plugin import catalog, upstream


def fetcher(tmp_path: Path, monkeypatch, *, fallback: bool = True):
    install(tmp_path, monkeypatch, fallback=fallback)
    entry = catalog.load(INSTANCE)
    return lambda: upstream.fix(
        entry.id, row=entry.row, fix_sha256=entry.fix_sha256, repo=entry.repo, number=entry.pull_number, files=entry.fix_files, fallback=entry.fix_fallback
    )


def test_retries_transient_failures(tmp_path: Path, monkeypatch) -> None:
    fetch = fetcher(tmp_path, monkeypatch, fallback=False)
    upstream.OPENER.failures = 2
    found = fetch()
    assert found == upstream.Fix(gold_patch(), "dataset") and len(upstream.OPENER.calls) == 3


def test_gives_up_with_a_plain_message(tmp_path: Path, monkeypatch) -> None:
    fetch = fetcher(tmp_path, monkeypatch, fallback=False)
    upstream.OPENER.dataset_down = True
    with pytest.raises(RuntimeError, match=r"could not fetch the SWE-bench Verified rows: HTTP 503 \(after 4 tries\) \(this instance has no other source"):
        fetch()
    assert not any("github.com" in url for url in upstream.OPENER.calls)


def test_finds_a_moved_row(tmp_path: Path, monkeypatch) -> None:
    fetch = fetcher(tmp_path, monkeypatch)
    upstream.OPENER.offset = 230  # the dataset gained rows before it
    assert fetch() == upstream.Fix(gold_patch(), "dataset")
    assert any("offset=200&length=100" in url for url in upstream.OPENER.calls)


def test_a_changed_row_falls_back_to_the_pull_request(tmp_path: Path, monkeypatch) -> None:
    fetch = fetcher(tmp_path, monkeypatch)
    upstream.OPENER.row = {**row(), "patch": "something else"}
    assert fetch() == upstream.Fix(gold_patch(), "pull_request")


def test_refuses_a_changed_row_without_a_fallback(tmp_path: Path, monkeypatch) -> None:
    fetch = fetcher(tmp_path, monkeypatch, fallback=False)
    upstream.OPENER.row = {**row(), "patch": "something else"}
    with pytest.raises(RuntimeError, match="different fix"):
        fetch()


def test_an_outage_falls_back_to_the_pull_request(tmp_path: Path, monkeypatch) -> None:
    fetch = fetcher(tmp_path, monkeypatch)
    upstream.OPENER.dataset_down = True
    assert fetch() == upstream.Fix(gold_patch(), "pull_request")
    assert f"https://github.com/{REPO}/pull/1.diff" in upstream.OPENER.calls


def test_both_down_says_what_failed(tmp_path: Path, monkeypatch) -> None:
    fetch = fetcher(tmp_path, monkeypatch)
    upstream.OPENER.dataset_down = upstream.OPENER.github_down = True
    with pytest.raises(RuntimeError, match=r"SWE-bench Verified rows: HTTP 503 .*; then could not fetch the pull request's diff: HTTP 503"):
        fetch()


def test_a_changed_pull_request_is_refused(tmp_path: Path, monkeypatch) -> None:
    fetch = fetcher(tmp_path, monkeypatch)
    upstream.OPENER.dataset_down = True
    upstream.OPENER.diff = pull_diff().replace("return a + b", "return b + a")
    with pytest.raises(RuntimeError, match="no longer gives the fix this version validated"):
        fetch()


def test_pull_fix_keeps_the_fix_files_in_order_without_index_lines() -> None:
    assert upstream.pull_fix(pull_diff(), ["calc/__init__.py"]) == gold_patch()
    two = (
        "diff --git a/b.py b/b.py\nindex 1..2 100644\n--- a/b.py\n+++ b/b.py\n@@ -1 +1 @@\n-x\n+y\n"
        "diff --git a/a.py b/a.py\nnew file mode 100644\nindex 0..3\n--- /dev/null\n+++ b/a.py\n@@ -0,0 +1 @@\n+z\n"
    )
    assert upstream.pull_fix(two, ["a.py", "b.py"]) == (
        "diff --git a/a.py b/a.py\nnew file mode 100644\n--- /dev/null\n+++ b/a.py\n@@ -0,0 +1 @@\n+z\n"
        "diff --git a/b.py b/b.py\n--- a/b.py\n+++ b/b.py\n@@ -1 +1 @@\n-x\n+y\n"
    )
    assert upstream.pull_fix(two, ["c.py"]) == ""


def test_refuses_a_cut_row(tmp_path: Path, monkeypatch) -> None:
    fetch = fetcher(tmp_path, monkeypatch, fallback=False)
    original = upstream.OPENER.__call__

    def cut(url, **options):
        response = original(url, **options)
        return upstream.Response(response.status, response.headers, response.body.replace(b'"truncated_cells": []', b'"truncated_cells": ["patch"]'))

    monkeypatch.setattr(upstream, "OPENER", cut)
    with pytest.raises(RuntimeError, match="cut row"):
        fetch()


def test_refuses_oversized_answers(monkeypatch) -> None:
    monkeypatch.setattr(upstream, "OPENER", lambda url, **options: upstream.Response(200, {}, b"x" * 11))
    with pytest.raises(RuntimeError, match="larger than this plugin accepts"):
        upstream.get("https://example.org/x", what="the thing", max_bytes=10, retries=())
