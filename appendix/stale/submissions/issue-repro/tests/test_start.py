"""start_instance: set-up runs in the background of the run's process, survives a call's budget,
is idempotent, starts every run clean, and refuses what it cannot set up in plain words."""

from __future__ import annotations

import importlib
import json
import threading
from pathlib import Path

import pytest
from synthetic import INSTANCE, ISSUE, arguments, install, make_instance

import verifier
from plugin import upstream
from plugin.repo import pin_instance, start_instance

plugin_repo = importlib.import_module("plugin.repo")


def test_set_up_lays_out_the_run(tmp_path: Path, monkeypatch) -> None:
    workspace, layout, reference = make_instance(tmp_path, monkeypatch)
    started = start_instance(arguments(), workspace)  # again: the same answer at once
    assert started.complete and started.instance == INSTANCE and started.root == f"issue-repro/{INSTANCE}"
    assert started.issue == ISSUE.strip() and started.test_dirs == ["tests"] and started.fit == "hosted"
    assert started.related_tests == ["tests/test_calc.py"] and started.related_head.startswith("tests/test_calc.py:\nfrom calc import add, mul")
    assert started.definitions == ["calc/__init__.py:4: def add(a, b):"]
    assert started.top_level == ["README.md", "calc/", "tests/"]
    ready = json.loads(layout.ready.read_text())
    assert ready["instance"] == INSTANCE and len(ready["setup_token"]) == 32 and (layout.root / "issue.md").read_text() == ISSUE.strip() + "\n"
    # The workspace holds only the reports; the checkout is in the scratch folder.
    assert sorted(path.name for path in layout.root.iterdir()) == [".judge", "issue.md"]
    assert (layout.repo / "calc" / "__init__.py").is_file() and not str(layout.repo).startswith(str(workspace))
    assert verifier.verify_output("start_instance", arguments(), started, str(workspace))["valid"]
    assert verifier.verify_output("pin_instance", arguments(), reference, str(workspace))["valid"]


def test_a_new_run_starts_clean(tmp_path: Path, monkeypatch) -> None:
    workspace, _ = install(tmp_path, monkeypatch)
    root = workspace / "issue-repro" / INSTANCE
    (root / ".judge").mkdir(parents=True)
    for name in ("judgement.json", "tests.diff", "ready.json"):
        (root / ".judge" / name).write_text("{}")
    (root / "reproduction" / "tests").mkdir(parents=True)
    (root / "reproduction" / "tests" / "test_old.py").write_text("x = 1\n")
    pinned = pin_instance(arguments(), workspace)
    assert pinned.prior_judgement_sha256  # the reference saw the old judgement
    start_instance(arguments(), workspace)
    assert not (root / ".judge" / "judgement.json").exists() and not (root / "reproduction").exists()


def test_set_up_continues_past_a_calls_budget(tmp_path: Path, monkeypatch) -> None:
    workspace, _ = install(tmp_path, monkeypatch)
    gate = threading.Event()
    original = plugin_repo.source_stage

    def slow(job):
        gate.wait(timeout=30)
        original(job)

    monkeypatch.setattr(plugin_repo, "source_stage", slow)
    monkeypatch.setattr(plugin_repo, "BUDGET", 0.2)
    first = start_instance(arguments(), workspace)
    assert not first.complete and "call start_instance again" in first.next and first.issue == ""
    assert verifier.verify_output("start_instance", arguments(), first, str(workspace))["valid"]
    with pytest.raises(RuntimeError, match="still running"):
        plugin_repo.current(workspace)
    gate.set()
    monkeypatch.setattr(plugin_repo, "BUDGET", 30.0)
    assert start_instance(arguments(), workspace).complete


def test_one_instance_per_run(tmp_path: Path, monkeypatch) -> None:
    workspace, _, _ = make_instance(tmp_path, monkeypatch)
    plugin_repo.SETUPS[(plugin_repo.workspace_key(workspace), "other__repo-1")] = plugin_repo.SETUPS[(plugin_repo.workspace_key(workspace), INSTANCE)]
    with pytest.raises(RuntimeError, match="a task works on one instance"):
        start_instance(arguments(), workspace)


@pytest.mark.parametrize(
    ("text", "words"),
    [
        ("example__calc-2", "is in SWE-bench Verified but not offered: its upstream test does not fail on the buggy commit"),
        ("example__calc-11", "closest offered: example__calc-1"),
        ("calc is broken", "is not an instance id"),
    ],
)
def test_refuses_instances_it_does_not_offer(tmp_path: Path, monkeypatch, text: str, words: str) -> None:
    workspace, _ = install(tmp_path, monkeypatch)
    with pytest.raises(ValueError, match=words):
        start_instance(arguments(text), workspace)
    found = verifier.verify_input("start_instance", arguments(text))
    assert not found["valid"] and words in found["message"]


def test_set_up_needs_no_dataset_request(tmp_path: Path, monkeypatch) -> None:
    workspace, fake = install(tmp_path, monkeypatch)
    fake.dataset_down = fake.github_down = True
    started = start_instance(arguments(), workspace)
    assert started.complete and started.issue == ISSUE.strip() and fake.dataset_calls() == 0


def test_set_up_fails_in_plain_words(tmp_path: Path, monkeypatch) -> None:
    workspace, _ = install(tmp_path, monkeypatch, issue=ISSUE + "tampered\n")  # the bundle no longer matches its digest
    with pytest.raises(RuntimeError, match="set-up failed: the bundled bug report of example__calc-1 does not match its digest"):
        start_instance(arguments(), workspace)


def test_an_outage_says_to_call_again(tmp_path: Path, monkeypatch) -> None:
    workspace, fake = install(tmp_path, monkeypatch)
    original = fake.__call__
    down = {"on": True}

    def flaky(url, **options):
        if down["on"] and "codeload" in url:
            return upstream.Response(503, {}, b"")
        return original(url, **options)

    monkeypatch.setattr(upstream, "OPENER", flaky)
    with pytest.raises(RuntimeError, match=r"HTTP 503 \(after \d+ tries\) \(a passing outage: call start_instance again to retry\)"):
        start_instance(arguments(), workspace)
    down["on"] = False
    assert start_instance(arguments(), workspace).complete


def test_refuses_an_archive_that_differs(tmp_path: Path, monkeypatch) -> None:
    workspace, fake = install(tmp_path, monkeypatch)
    original = fake.__call__

    def other(url, **options):
        response = original(url, **options)
        if "codeload" in url:
            import synthetic

            files = {**synthetic.FILES, "calc/extra.py": "x = 1\n"}
            monkeypatch.setattr(synthetic, "FILES", files)
            body = synthetic.tarball()
            return upstream.Response(200, {}, body)
        return response

    monkeypatch.setattr(upstream, "OPENER", other)
    with pytest.raises(RuntimeError, match="differs from the checkout this plugin validated"):
        start_instance(arguments(), workspace)


def test_tools_need_this_runs_set_up(tmp_path: Path, monkeypatch) -> None:
    workspace, _ = install(tmp_path, monkeypatch)
    with pytest.raises(RuntimeError, match="call start_instance first"):
        plugin_repo.current(workspace)
