"""The verifier's per-tool checks: every tool's input is bounded before it runs and its output is held
to what the tool must return; the task's verdict is in test_judge.py."""

from __future__ import annotations

import dataclasses
import importlib
from pathlib import Path

import pytest
from slimconfig import build_output
from synthetic import INSTANCE, arguments, install, make_instance

import verifier
from contract import (
    JudgeOutput,
    ListFilesInput,
    ReadFileInput,
    RunTestsInput,
    SearchInput,
    WriteMode,
    WriteTestInput,
)
from plugin.files import write_test
from plugin.judge import judge

plugin_judge = importlib.import_module("plugin.judge")


def valid(found: dict) -> bool:
    assert set(found) == {"valid", "score", "message", "details"} and 0.0 <= found["score"] <= 1.0
    return found["valid"]


@pytest.mark.parametrize(
    ("tool", "value", "ok"),
    [
        ("list_files", ListFilesInput(path="tests", max_entries=10), True),
        ("list_files", ListFilesInput(path="../x", max_entries=10), False),
        ("list_files", ListFilesInput(path="", max_entries=501), False),
        ("read_file", ReadFileInput(path="calc/__init__.py", start_line=1, max_lines=200), True),
        ("read_file", ReadFileInput(path=".git/HEAD", start_line=1, max_lines=5), False),
        ("read_file", ReadFileInput(path="x.py", start_line=0, max_lines=5), False),
        ("search", SearchInput(pattern="def", glob="*.py", max_hits=50), True),
        ("search", SearchInput(pattern="", glob="*.py", max_hits=5), False),
        ("search", SearchInput(pattern="x", glob="../*", max_hits=5), False),
        ("write_test", WriteTestInput(path="tests/test_x.py", mode=WriteMode.CREATE, content="x = 1\n", run=False), True),
        ("write_test", WriteTestInput(path="testing/python/metafunc.py", mode=WriteMode.APPEND, content="x = 1\n", run=True), True),
        ("write_test", WriteTestInput(path="tests/conftest.py", mode=WriteMode.CREATE, content="x", run=False), False),
        ("write_test", WriteTestInput(path="tests/data.txt", mode=WriteMode.CREATE, content="x", run=False), False),
        ("write_test", WriteTestInput(path="tests/test_x.py", mode=WriteMode.CREATE, content="#" * 70000, run=False), False),
        ("run_tests", RunTestsInput(tests=["tests/test_calc.py::test_mul"], max_lines=20), True),
        ("run_tests", RunTestsInput(tests=["-x"], max_lines=20), False),
        ("run_tests", RunTestsInput(tests=[], max_lines=20), False),
        ("run_tests", RunTestsInput(tests=["tests/test_calc.py"], max_lines=61), False),
    ],
)
def test_inputs_are_bounded(tool: str, value, ok: bool) -> None:
    assert valid(verifier.verify_input(tool, value)) is ok


def test_instance_inputs_follow_the_catalog(tmp_path: Path, monkeypatch) -> None:
    install(tmp_path, monkeypatch)
    for tool in ("pin_instance", "start_instance", "judge"):
        assert valid(verifier.verify_input(tool, arguments()))
        assert valid(verifier.verify_input(tool, arguments("https://github.com/example/calc/pull/1")))
        found = verifier.verify_input(tool, arguments("example__calc-2"))
        assert not valid(found) and "not offered" in found["message"]


def test_judge_output_must_match_its_record(tmp_path: Path, monkeypatch) -> None:
    workspace, _, _ = make_instance(tmp_path, monkeypatch)
    write_test(WriteTestInput(path="tests/test_calc.py", mode=WriteMode.APPEND, content="\n\ndef test_add_sums():\n    assert add(2, 3) == 5\n", run=False), workspace)
    judged = judge(arguments(), workspace)
    assert valid(verifier.verify_output("judge", arguments(), judged, str(workspace)))
    lying = build_output({**judged.__dict__, "new_tests": ["tests/test_calc.py::test_other"]}, JudgeOutput)
    assert not valid(verifier.verify_output("judge", arguments(), lying, str(workspace)))
    unfinished = build_output({**judged.__dict__, "complete": False, "recorded": False, "next": "call judge again"}, JudgeOutput)
    assert valid(verifier.verify_output("judge", arguments(), unfinished, str(workspace)))
    quiet = build_output({**judged.__dict__, "complete": False, "recorded": False, "next": ""}, JudgeOutput)
    assert not valid(verifier.verify_output("judge", arguments(), quiet, str(workspace)))
    chatty = build_output({**judged.__dict__, "next": "Runs timed out (buggy_1): ..."}, JudgeOutput)
    assert not valid(verifier.verify_output("judge", arguments(), chatty, str(workspace)))


def test_judge_output_names_a_timed_out_run(tmp_path: Path, monkeypatch) -> None:
    workspace, _, _ = make_instance(tmp_path, monkeypatch)
    write_test(WriteTestInput(path="tests/test_calc.py", mode=WriteMode.APPEND, content="\n\ndef test_add_sums():\n    assert add(2, 3) == 5\n", run=False), workspace)
    real = plugin_judge.run_suite
    monkeypatch.setattr(plugin_judge, "run_suite", lambda *a, **k: dataclasses.replace(real(*a, **k), timed_out=k.get("label") == "judge-fixed_2"))
    judged = judge(arguments(), workspace)
    assert "fixed_2" in judged.next and valid(verifier.verify_output("judge", arguments(), judged, str(workspace)))
    silent = build_output({**judged.__dict__, "next": ""}, JudgeOutput)
    assert not valid(verifier.verify_output("judge", arguments(), silent, str(workspace)))


def test_write_output_lists_only_its_own_tests(tmp_path: Path, monkeypatch) -> None:
    workspace, _, _ = make_instance(tmp_path, monkeypatch)
    given = WriteTestInput(path="tests/test_calc.py", mode=WriteMode.APPEND, content="\n\ndef test_add_sums():\n    assert add(2, 3) == 5\n", run=True)
    made = write_test(given, workspace)
    assert valid(verifier.verify_output("write_test", given, made, str(workspace)))
    other = made.__class__(**{**made.__dict__, "tests": ["tests/test_other.py::test_x"]})
    assert not valid(verifier.verify_output("write_test", given, other, str(workspace)))
    no_run = made.__class__(**{**made.__dict__, "run": None})
    assert not valid(verifier.verify_output("write_test", given, no_run, str(workspace)))


def test_the_verdict_is_deterministic_and_names_every_constraint(tmp_path: Path, monkeypatch) -> None:
    from synthetic import TASK, submission

    workspace, _, reference = make_instance(tmp_path, monkeypatch)
    found = verifier.verify_task(TASK, arguments(), submission([], []), reference, str(workspace))
    assert found == verifier.verify_task(TASK, arguments(), submission([], []), reference, str(workspace))
    ids = [row["id"] for row in found["details"]["constraints"]]
    assert ids == [
        "instance-offered", "submitted-instance", "claim-written", "judged", "judged-this-run", "judgement-authentic",
        "files-as-judged", "submission-matches", "only-test-files", "source-untouched", "existing-tests-kept", "minimal",
        "not-skipped", "tests-behaviour", "runs-complete", "stable", "fails-on-buggy", "passes-with-fix", "decoy-unchanged",
        "existing-unaffected",
    ]  # fmt: skip
    assert found["details"]["instance"] == INSTANCE and found["score"] <= 0.99
