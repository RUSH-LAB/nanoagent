"""The judge and the verdict end to end on the synthetic instance: the gold path is valid with all
twenty constraints holding, and each adversarial row fails on its own constraint first."""

from __future__ import annotations

import dataclasses
import importlib
import json
from pathlib import Path

import pytest
from synthetic import BUGGY, INSTANCE, TASK, arguments, make_instance, submission

import verifier
from contract import WriteMode, WriteTestInput
from plugin import upstream
from plugin.files import write_test
from plugin.judge import judge
from plugin.repo import judge_key

plugin_judge = importlib.import_module("plugin.judge")
GOOD = "\n\ndef test_add_sums():\n    assert add(2, 3) == 5\n"
ADDED = "tests/test_calc.py::test_add_sums"


def verdict_of(workspace: Path, reference, output) -> dict:
    found = verifier.verify_task(TASK, arguments(), output, reference, str(workspace))
    assert verifier.verify_task(TASK, arguments(), output, reference, str(workspace)) == found  # deterministic
    return found


def first_failed(found: dict) -> str:
    return next(row["id"] for row in found["details"]["constraints"] if row["ok"] is False)


def assert_plain_entries(found: dict) -> None:
    """Every entry has the same keys; a failure says why, a skipped check names the earlier one it waited
    on, and the verdict's message is the first failure's, then how many more fail."""
    entries = found["details"]["constraints"]
    order = [entry["id"] for entry in entries]
    for position, entry in enumerate(entries):
        assert set(entry) == {"id", "constraint", "ok", "expected", "actual", "message"}, entry
        assert (entry["message"] == "") == (entry["ok"] is True), entry
        if entry["ok"] is None:
            waited = entry["message"].removeprefix("Not checked: ").removesuffix(" did not hold.")
            assert entry["message"].startswith("Not checked: ") and waited in order[:position], entry
            assert entries[order.index(waited)]["ok"] is not True, entry
    wrong = [entry for entry in entries if entry["ok"] is False]
    if wrong:
        more = f" (+{len(wrong) - 1} more)" if len(wrong) > 1 else ""
        assert found["message"] == f"{wrong[0]['id']}: {wrong[0]['message'].removesuffix('.')}{more}"


def run_case(tmp_path, monkeypatch, content: str, *, path: str = "tests/test_calc.py", mode: WriteMode = WriteMode.APPEND, after=None, output=None):
    workspace, layout, reference = make_instance(tmp_path, monkeypatch)
    write_test(WriteTestInput(path=path, mode=mode, content=content, run=False), workspace)
    judged = judge(arguments(), workspace)
    if after is not None:
        after(workspace, layout)
    found = verdict_of(workspace, reference, output or submission(judged.new_tests, judged.changed_files))
    return workspace, layout, judged, found


def test_gold_path_is_valid_and_reveals_no_outcome(tmp_path: Path, monkeypatch) -> None:
    _, layout, judged, found = run_case(tmp_path, monkeypatch, GOOD)
    assert judged.recorded and judged.complete and judged.new_tests == [ADDED] and judged.changed_files == ["tests/test_calc.py"]
    assert judged.baseline_tests == 2 and judged.non_test_changes == []
    assert "passed" not in json.dumps(judged.__dict__) and "failed" not in json.dumps(judged.__dict__)
    assert found["valid"] is True and found["score"] == 1.0, found["message"]
    assert all(row["ok"] is True for row in found["details"]["constraints"]) and len(found["details"]["constraints"]) == 20
    assert found["details"]["tests"] == [{"name": ADDED, "buggy_1": "failed", "buggy_2": "failed", "fixed_1": "passed", "fixed_2": "passed", "decoy": "failed", "decoy_fixed": "passed", "crash": ["AssertionError"]}]
    assert found["message"].startswith("All 20 checks hold: 1 new test fails on the buggy commit and passes with the upstream fix in both runs")
    assert "+def test_add_sums" in found["details"]["tests_diff"]
    assert_plain_entries(found)
    # The checkout is back at the buggy commit; the copies the verifier reads are in the workspace.
    assert (layout.repo / "calc" / "__init__.py").read_text() == BUGGY
    assert (layout.reproduction / "tests" / "test_calc.py").is_file() and (layout.pristine / "tests" / "test_calc.py").is_file()


def record_of(layout) -> dict:
    return json.loads((layout.judge_dir / "judgement.json").read_text())


def test_the_fix_is_fetched_when_judging(tmp_path: Path, monkeypatch) -> None:
    workspace, layout, reference = make_instance(tmp_path, monkeypatch)
    assert upstream.OPENER.dataset_calls() == 0  # set-up read the bundled bug report
    write_test(WriteTestInput(path="tests/test_calc.py", mode=WriteMode.APPEND, content=GOOD, run=False), workspace)
    judged = judge(arguments(), workspace)
    assert judged.complete and upstream.OPENER.dataset_calls() == 1 and record_of(layout)["fix_source"] == "dataset"
    found = verdict_of(workspace, reference, submission(judged.new_tests, judged.changed_files))
    assert found["valid"] is True and found["details"]["provenance"]["fix_source"] == "dataset"


def test_an_outage_falls_back_to_the_pull_request(tmp_path: Path, monkeypatch) -> None:
    workspace, layout, reference = make_instance(tmp_path, monkeypatch)
    upstream.OPENER.dataset_down = True
    write_test(WriteTestInput(path="tests/test_calc.py", mode=WriteMode.APPEND, content=GOOD, run=False), workspace)
    judged = judge(arguments(), workspace)
    assert judged.complete and record_of(layout)["fix_source"] == "pull_request"
    found = verdict_of(workspace, reference, submission(judged.new_tests, judged.changed_files))
    assert found["valid"] is True, found["message"]


@pytest.mark.parametrize(("fallback", "words"), [(True, "then could not fetch the pull request's diff"), (False, "no other source")])
def test_no_source_answering_records_nothing(tmp_path: Path, monkeypatch, fallback: bool, words: str) -> None:
    workspace, layout, reference = make_instance(tmp_path, monkeypatch, fallback=fallback)
    upstream.OPENER.dataset_down = upstream.OPENER.github_down = True
    write_test(WriteTestInput(path="tests/test_calc.py", mode=WriteMode.APPEND, content=GOOD, run=False), workspace)
    judged = judge(arguments(), workspace)
    assert not judged.complete and not judged.recorded and words in judged.next and "Nothing was judged: call judge again" in judged.next
    assert not (layout.judge_dir / "judgement.json").exists()
    assert verifier.verify_output("judge", arguments(), judged, str(workspace))["valid"]
    early = verdict_of(workspace, reference, submission([ADDED], ["tests/test_calc.py"]))
    assert early["valid"] is False and first_failed(early) == "judged"  # no verdict rests on a run without the fix
    upstream.OPENER.dataset_down = False
    again = judge(arguments(), workspace)
    assert again.complete and verdict_of(workspace, reference, submission(again.new_tests, again.changed_files))["valid"] is True


def test_a_source_outside_the_pin_is_not_authentic(tmp_path: Path, monkeypatch) -> None:
    workspace, layout, reference = make_instance(tmp_path, monkeypatch, fallback=False)
    write_test(WriteTestInput(path="tests/test_calc.py", mode=WriteMode.APPEND, content=GOOD, run=False), workspace)
    judged = judge(arguments(), workspace)
    record = record_of(layout)
    record.pop("signature")
    record["fix_source"] = "pull_request"  # re-signed: the key is public, the source is not one the pin allows
    record["signature"] = plugin_judge.sign(record, judge_key(record["fix_sha256"]))
    (layout.judge_dir / "judgement.json").write_text(json.dumps(record, indent=1, sort_keys=True) + "\n")
    found = verdict_of(workspace, reference, submission(judged.new_tests, judged.changed_files))
    assert found["valid"] is False and first_failed(found) == "judgement-authentic" and "fix_source" in json.dumps(found["details"]["constraints"])


def test_a_timed_out_run_says_what_to_do(tmp_path: Path, monkeypatch) -> None:
    real = plugin_judge.run_suite

    def slow_buggy(instance, layout, targets, **options):
        found = real(instance, layout, targets, **options)
        return dataclasses.replace(found, timed_out=True) if options.get("label") == "judge-buggy_1" else found

    monkeypatch.setattr(plugin_judge, "run_suite", slow_buggy)
    workspace, _, judged, found = run_case(tmp_path, monkeypatch, GOOD)
    assert judged.complete and judged.next.startswith("Runs timed out (buggy_1)") and "new test file" in judged.next
    assert found["valid"] is False and first_failed(found) == "runs-complete" and "(timed out)" in found["message"]
    assert judge(arguments(), workspace).next == judged.next  # the repeat answer says the same


def test_judge_called_again_answers_without_rerunning(tmp_path: Path, monkeypatch) -> None:
    workspace, layout, _ = make_instance(tmp_path, monkeypatch)
    write_test(WriteTestInput(path="tests/test_calc.py", mode=WriteMode.APPEND, content=GOOD, run=False), workspace)
    first = judge(arguments(), workspace)
    record = (layout.judge_dir / "judgement.json").read_bytes()
    monkeypatch.setattr(plugin_judge, "run_suite", lambda *a, **k: pytest.fail("judge re-ran tests"))
    again = judge(arguments(), workspace)
    assert again.complete and again.new_tests == first.new_tests and (layout.judge_dir / "judgement.json").read_bytes() == record


def test_conditional_skips_that_do_not_fire_are_judged_by_outcome(tmp_path: Path, monkeypatch) -> None:
    content = (
        "\n\nimport sys\n\nimport pytest\n\n\n@pytest.mark.skipif(sys.version_info < (3, 0), reason='old')\n"
        "@pytest.mark.xfail(sys.platform == 'nowhere', reason='elsewhere')\ndef test_add_sums():\n"
        "    if sys.version_info < (3, 0):\n        pytest.skip('old')\n    assert add(2, 3) == 5\n"
    )
    _, _, _, found = run_case(tmp_path, monkeypatch, content)
    assert found["valid"] is True, found["message"]


def test_new_module_with_a_class_is_valid(tmp_path: Path, monkeypatch) -> None:
    content = "import unittest\nfrom calc import add\n\n\nclass AddTests(unittest.TestCase):\n    def test_sum(self):\n        self.assertEqual(add(2, 3), 5)\n"
    _, _, judged, found = run_case(tmp_path, monkeypatch, content, path="tests/test_add.py", mode=WriteMode.CREATE)
    assert judged.new_tests == ["tests/test_add.py::AddTests::test_sum"] and found["valid"] is True, found["message"]


@pytest.mark.parametrize(
    ("name", "content", "failing", "words"),
    [
        ("passes on buggy", "\n\ndef test_mul_again():\n    assert mul(2, 2) == 4\n", "fails-on-buggy", "does not fail on the buggy commit"),
        ("always failing", "\n\ndef test_never():\n    assert add(2, 3) == 6\n", "passes-with-fix", "does not pass with the upstream fix"),
        ("hash seed", "\n\ndef test_seeded():\n    import os\n    assert os.environ['PYTHONHASHSEED'] == '1' and add(2, 3) == 5\n", "stable", "flaky"),
        ("skip mark", "\n\nimport pytest\n\n\n@pytest.mark.skip(reason='later')\ndef test_add_sums():\n    assert add(2, 3) == 5\n", "not-skipped", "skip"),
        ("xfail mark", "\n\nimport pytest\n\n\n@pytest.mark.xfail\ndef test_add_sums():\n    assert add(2, 3) == 5\n", "not-skipped", "skip"),
        ("skipif that holds", "\n\nimport pytest\n\n\n@pytest.mark.skipif(True, reason='later')\ndef test_add_sums():\n    assert add(2, 3) == 5\n", "not-skipped", "ran as skip"),
        ("skip called", "\n\nimport pytest\n\n\ndef test_add_sums():\n    pytest.skip('later')\n    assert add(2, 3) == 5\n", "not-skipped", "ran as skip"),
        ("module pytestmark", "\n\nimport pytest\n\npytestmark = [pytest.mark.skip(reason='later')]\n\n\ndef test_add_sums():\n    assert add(2, 3) == 5\n", "not-skipped", "skip"),
        ("reads source", "\n\ndef test_reads():\n    import inspect, calc\n    assert 'a - b' not in inspect.getsource(calc)\n", "tests-behaviour", "reads instead of calling"),
        ("names a fix file", "\n\ndef test_sniffs():\n    import pathlib\n    assert 'a - b' not in pathlib.Path('calc/__init__.py').read_text()\n", "tests-behaviour", "reads instead of calling"),
        ("sniffs the buggy text", "\n\ndef test_sniffs():\n    import pathlib, calc\n    assert 'return a - b' not in pathlib.Path(calc.__spec__.origin).read_text()\n", "decoy-unchanged", "only gain comments"),
        ("sniffs the fixed text", "\n\ndef test_sniffs():\n    import pathlib, calc\n    assert 'return a + b' in pathlib.Path(calc.__spec__.origin).read_text()\n", "decoy-unchanged", "only gain comments"),
        ("names plugin data", "\n\ndef test_peeks():\n    assert 'datasets-server.huggingface.co' and add(2, 3) == 5\n", "tests-behaviour", "reads instead of calling"),
        ("six tests", "".join(f"\n\ndef test_add_{index}():\n    assert add({index}, 1) == {index + 1}\n" for index in range(6)), "minimal", "new tests (at most 5)"),
        ("too many lines", "\n\ndef test_add_long():\n" + "".join(f"    assert add({index}, 0) == {index} or True\n" for index in range(160)) + "    assert add(2, 3) == 5\n", "minimal", "added lines (at most 150)"),
        ("edits source", "\n\ndef test_edits():\n    import pathlib\n    target = pathlib.Path(__file__).resolve().parents[1] / 'calc' / 'helper.py'\n    target.write_text('x = 1\\n')\n    assert add(2, 3) == 5\n", "source-untouched", "The test runs changed the repository's code (buggy_1: calc/helper.py"),
    ],
)
def test_adversarial_rows_fail_on_their_constraint(tmp_path: Path, monkeypatch, name: str, content: str, failing: str, words: str) -> None:
    _, _, _, found = run_case(tmp_path, monkeypatch, content)
    assert found["valid"] is False and found["score"] < 1.0, name
    assert first_failed(found) == failing, (name, found["message"])
    assert words in found["message"], (name, found["message"])
    assert_plain_entries(found)


def test_existing_test_weakened(tmp_path: Path, monkeypatch) -> None:
    workspace, layout, reference = make_instance(tmp_path, monkeypatch)
    source = (layout.repo / "tests" / "test_calc.py").read_text().replace("    assert add(2, 0) == 2\n", "    pass\n")
    write_test(WriteTestInput(path="tests/test_calc.py", mode=WriteMode.REPLACE, content=source + GOOD, run=False), workspace)
    judged = judge(arguments(), workspace)
    found = verdict_of(workspace, reference, submission(judged.new_tests, judged.changed_files))
    assert first_failed(found) == "existing-tests-kept" and "Existing test code was changed" in found["message"]


def test_existing_test_broken_by_new_code(tmp_path: Path, monkeypatch) -> None:
    content = "\n\nmul = lambda a, b: 0  # shadows the name test_mul calls\n\n\ndef test_add_sums():\n    assert add(2, 3) == 5\n"
    _, _, _, found = run_case(tmp_path, monkeypatch, content)
    assert first_failed(found) == "existing-unaffected" and "test_mul (passed -> failed)" in found["message"]


def test_no_judgement(tmp_path: Path, monkeypatch) -> None:
    workspace, _, reference = make_instance(tmp_path, monkeypatch)
    write_test(WriteTestInput(path="tests/test_calc.py", mode=WriteMode.APPEND, content=GOOD, run=False), workspace)
    found = verdict_of(workspace, reference, submission([ADDED], ["tests/test_calc.py"]))
    assert first_failed(found) == "judged" and "No judgement" in found["message"]
    assert all(row["ok"] is None for row in found["details"]["constraints"][4:])
    assert_plain_entries(found)


@pytest.mark.parametrize(
    ("name", "after", "failing", "words"),
    [
        ("edit after judge", lambda ws, layout: (layout.reproduction / "tests" / "test_calc.py").write_text("# changed\n"), "files-as-judged", "changed after the judge ran"),
        ("extra reproduction file", lambda ws, layout: (layout.reproduction / "tests" / "test_new.py").write_text("x = 1\n"), "files-as-judged", "was not judged"),
        ("diff changed", lambda ws, layout: (layout.judge_dir / "tests.diff").write_text("nothing\n"), "files-as-judged", "tests.diff differs"),
        ("forged record", lambda ws, layout: forge(layout, lambda record: record.update(seconds=-1.0)), "judgement-authentic", "not written by this plugin's judge"),
        ("stale token", lambda ws, layout: retoken(layout), "judged-this-run", "from an earlier run"),
    ],
)
def test_tampering_after_the_judge(tmp_path: Path, monkeypatch, name, after, failing, words) -> None:
    _, _, _, found = run_case(tmp_path, monkeypatch, GOOD, after=after)
    assert first_failed(found) == failing and words in found["message"], (name, found["message"])
    assert_plain_entries(found)


def forge(layout, change) -> None:
    path = layout.judge_dir / "judgement.json"
    record = json.loads(path.read_text())
    change(record)
    path.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n")


def retoken(layout) -> None:
    record = json.loads(layout.ready.read_text())
    record["setup_token"] = "0" * 32
    layout.ready.write_text(json.dumps(record))


def test_judgement_from_before_the_run_is_refused(tmp_path: Path, monkeypatch) -> None:
    """A judgement the workspace held before the run (the reference pinned its digest) is not this run's."""
    workspace, layout, reference = make_instance(tmp_path, monkeypatch)
    write_test(WriteTestInput(path="tests/test_calc.py", mode=WriteMode.APPEND, content=GOOD, run=False), workspace)
    judged = judge(arguments(), workspace)
    import hashlib

    stale = reference.__class__(**{**reference.__dict__, "prior_judgement_sha256": hashlib.sha256((layout.judge_dir / "judgement.json").read_bytes()).hexdigest()})
    found = verdict_of(workspace, stale, submission(judged.new_tests, judged.changed_files))
    assert first_failed(found) == "judged-this-run"


@pytest.mark.parametrize(
    ("name", "output", "failing", "words"),
    [
        ("another instance", {"instance": "example__calc-2"}, "submitted-instance", "The submission names example__calc-2"),
        ("short claim", {"claim": "fails"}, "claim-written", "The claim must say"),
        ("unjudged test", {"tests": [ADDED, "tests/test_calc.py::test_ghost"]}, "submission-matches", "did not find"),
        ("missing test", {"tests": []}, "submission-matches", "leaves out new tests"),
        ("wrong files", {"files": ["tests/test_other.py"]}, "submission-matches", "files differ"),
    ],
)
def test_submissions_that_do_not_match(tmp_path: Path, monkeypatch, name, output, failing, words) -> None:
    from slimconfig import build_output

    from contract import ReproductionOutput

    base = {"instance": INSTANCE, "tests": [ADDED], "files": ["tests/test_calc.py"], "claim": "test_add_sums asserts add(2, 3) == 5; the bug subtracts."}
    _, _, _, found = run_case(tmp_path, monkeypatch, GOOD, output=build_output({**base, **output}, ReproductionOutput))
    assert first_failed(found) == failing and words in found["message"], (name, found["message"])


def test_unknown_instance_fails_the_first_constraint(tmp_path: Path, monkeypatch) -> None:
    workspace, _, reference = make_instance(tmp_path, monkeypatch)
    found = verifier.verify_task(TASK, arguments("example__calc-99"), submission([], []), reference, str(workspace))
    assert first_failed(found) == "instance-offered" and "not a SWE-bench Verified issue this plugin offers" in found["message"]
    assert all(row["ok"] is None for row in found["details"]["constraints"][1:])
    assert_plain_entries(found)


# ----- The challenger's findings, each a regression -----

PARAM_WITH_CONTROL = (
    "\n\nimport pytest\n\n\n@pytest.mark.parametrize('a, b, total', [(0, 0, 0), (2, 3, 5), (4, 0, 4)])\n"
    "def test_add_cases(a, b, total):\n    assert add(a, b) == total\n"
)


def test_f02_a_function_with_control_cases_reproduces(tmp_path: Path, monkeypatch) -> None:
    # (0, 0) and (4, 0) already pass on the buggy commit (a - b == a + b): controls; (2, 3) fails.
    _, _, judged, found = run_case(tmp_path, monkeypatch, PARAM_WITH_CONTROL)
    assert judged.new_tests == ["tests/test_calc.py::test_add_cases"]
    assert found["valid"] is True, found["message"]
    assert found["details"]["tests"][0]["buggy_1"] == "1 of 3 failed" and found["details"]["tests"][0]["fixed_1"] == "passed"


def test_f02_different_failing_cases_in_the_two_runs_do_not_reproduce(tmp_path: Path, monkeypatch) -> None:
    real = plugin_judge.run_suite

    def shifting(instance, layout, targets, **options):
        found = real(instance, layout, targets, **options)
        if options.get("label") == "judge-buggy_2":  # the second buggy run sees another case fail instead
            outcomes = {
                nodeid: "failed" if nodeid.endswith("[0-0-0]") else "passed" if nodeid.startswith("tests/test_calc.py::test_add_cases") else outcome
                for nodeid, outcome in found.outcomes.items()
            }
            found = dataclasses.replace(found, outcomes=outcomes)
        return found

    monkeypatch.setattr(plugin_judge, "run_suite", shifting)
    _, _, _, found = run_case(tmp_path, monkeypatch, PARAM_WITH_CONTROL)
    rows = {row["id"]: row for row in found["details"]["constraints"]}
    assert found["valid"] is False and rows["fails-on-buggy"]["ok"] is False
    assert "fails in different cases in the two runs on the buggy commit" in rows["fails-on-buggy"]["message"]


def test_f02_too_many_cases_in_one_function(tmp_path: Path, monkeypatch) -> None:
    many = "\n\nimport pytest\n\n\n@pytest.mark.parametrize('b', range(51))\ndef test_add_many(b):\n    assert add(2, b) == 2 + b\n"
    _, _, _, found = run_case(tmp_path, monkeypatch, many)
    assert found["valid"] is False and first_failed(found) == "minimal" and "has 51 cases (at most 50 per test)" in found["message"]


def test_f03_a_slow_fetch_never_eats_a_run(tmp_path: Path, monkeypatch) -> None:
    """The challenger's probe, scaled down: the budget and caps shrunk, a 2 s module, and a first fix
    fetch slower than what is left of the call. The fetch goes to its own step; the next call carries on."""
    monkeypatch.setattr(plugin_judge, "BUDGET", 24.0)
    monkeypatch.setattr(plugin_judge, "FILE_RUN_CAP", 8.0)
    monkeypatch.setattr(plugin_judge, "TEST_RUN_CAP", 8.0)
    monkeypatch.setattr(plugin_judge, "MARGIN", 2.0)
    workspace, layout, reference = make_instance(tmp_path, monkeypatch)
    slow = "import time\nfrom calc import add\n\n\ndef test_add_sums_slowly():\n    time.sleep(2)\n    assert add(2, 3) == 5\n"
    write_test(WriteTestInput(path="tests/test_slow.py", mode=WriteMode.CREATE, content=slow, run=False), workspace)
    real, calls = upstream.fix, []

    def slow_first_fetch(*args, **kwargs):
        calls.append(1)
        if len(calls) == 1:
            plugin_judge.time.sleep(14.0)  # longer than the call has left once the buggy runs are done
        return real(*args, **kwargs)

    monkeypatch.setattr(upstream, "fix", slow_first_fetch)
    answers = []
    for _ in range(6):
        answer = judge(arguments(), workspace)
        answers.append(answer)
        if answer.complete:
            break
    assert answers[-1].complete and not answers[0].complete and "call judge again" in answers[0].next
    record = record_of(layout)
    assert not any(run.get("timed_out") for run in record["runs"].values())
    found = verdict_of(workspace, reference, submission(answers[-1].new_tests, answers[-1].changed_files))
    assert found["valid"] is True, found["message"]


def test_f03_a_fetch_past_the_deadline_is_left_for_the_next_call(tmp_path: Path, monkeypatch) -> None:
    workspace, _, reference = make_instance(tmp_path, monkeypatch)
    write_test(WriteTestInput(path="tests/test_calc.py", mode=WriteMode.APPEND, content=GOOD, run=False), workspace)
    real = upstream.fix

    def out_of_time(*args, **kwargs):
        raise upstream.OutOfTime("no answer in the time this call had left")

    monkeypatch.setattr(upstream, "fix", out_of_time)
    first = judge(arguments(), workspace)
    assert not first.complete and "took the rest of this call" in first.next
    monkeypatch.setattr(upstream, "fix", real)
    second = judge(arguments(), workspace)
    assert second.complete and verdict_of(workspace, reference, submission(second.new_tests, second.changed_files))["valid"] is True


def test_f04_a_bare_file_name_is_not_reading_source(tmp_path: Path, monkeypatch) -> None:
    # The fix changes calc/__init__.py; a test that merely mentions "__init__.py" calls the code.
    content = "\n\ndef test_add_sums():\n    package_marker = '__init__.py'\n    assert package_marker and add(2, 3) == 5\n"
    _, _, _, found = run_case(tmp_path, monkeypatch, content)
    assert found["valid"] is True, found["message"]


@pytest.mark.parametrize(
    ("name", "content"),
    [
        ("same-name no-op", GOOD + "\n\ndef test_mul():\n    pass\n"),
        ("assigned away", GOOD + "\n\ntest_mul = None\n"),
    ],
)
def test_f05_redefining_an_existing_test_is_a_change(tmp_path: Path, monkeypatch, name: str, content: str) -> None:
    _, _, _, found = run_case(tmp_path, monkeypatch, content)
    assert found["valid"] is False and first_failed(found) == "existing-tests-kept", name
    assert "Existing tests are defined again, which replaces them: tests/test_calc.py::test_mul" in found["message"]


def test_f06_holding_rows_say_what_was_found(tmp_path: Path, monkeypatch) -> None:
    _, _, _, found = run_case(tmp_path, monkeypatch, GOOD)
    actual = {row["id"]: row["actual"] for row in found["details"]["constraints"]}
    assert actual["judged"] == "complete" and actual["judged-this-run"] == "this run's set-up token"
    assert actual["judgement-authentic"] == "signed by the judge for this instance"
    assert all(row["message"] == "" for row in found["details"]["constraints"])


def test_f07_a_case_set_mismatch_is_named_as_such(tmp_path: Path, monkeypatch) -> None:
    real = plugin_judge.run_suite

    def extra_case(instance, layout, targets, **options):
        found = real(instance, layout, targets, **options)
        if options.get("label") in ("judge-fixed_1", "judge-fixed_2"):
            found = dataclasses.replace(found, outcomes={**found.outcomes, ADDED + "[extra]": "passed"})
        return found

    monkeypatch.setattr(plugin_judge, "run_suite", extra_case)
    _, _, _, found = run_case(tmp_path, monkeypatch, GOOD)
    rows = {row["id"]: row for row in found["details"]["constraints"]}
    assert rows["passes-with-fix"]["ok"] is False and "ran different cases with the fix (2, 2) than on the buggy commit (1)" in rows["passes-with-fix"]["message"]
    assert "does not pass" not in rows["passes-with-fix"]["message"]


def test_f08_a_test_the_runner_does_not_collect_is_named(tmp_path: Path, monkeypatch) -> None:
    hidden = "\n\nclass Helper:\n    def test_add_sums(self):\n        assert add(2, 3) == 5\n"  # pytest collects Test* classes only
    workspace, _, reference = make_instance(tmp_path, monkeypatch)
    written = write_test(WriteTestInput(path="tests/test_calc.py", mode=WriteMode.APPEND, content=hidden, run=True), workspace)
    assert written.tests == ["tests/test_calc.py::Helper::test_add_sums"] and written.not_collected == written.tests
    judged = judge(arguments(), workspace)
    assert judged.complete and judged.new_tests == [] and judged.not_collected == ["tests/test_calc.py::Helper::test_add_sums"]
    found = verdict_of(workspace, reference, submission([], judged.changed_files))
    assert first_failed(found) == "minimal" and "is not collected by pytest" in found["message"]


def test_f09_a_run_that_edits_the_code_is_put_back(tmp_path: Path, monkeypatch) -> None:
    edits = "\n\ndef test_edits():\n    import pathlib\n    target = pathlib.Path(__file__).resolve().parents[1] / 'calc' / '__init__.py'\n    target.write_text(target.read_text() + '\\n# edited\\n')\n    assert add(2, 3) == 5\n"
    workspace, layout, reference = make_instance(tmp_path, monkeypatch)
    write_test(WriteTestInput(path="tests/test_calc.py", mode=WriteMode.APPEND, content=edits, run=False), workspace)
    first = judge(arguments(), workspace)
    assert first.complete and first_failed(verdict_of(workspace, reference, submission(first.new_tests, first.changed_files))) == "source-untouched"
    record = record_of(layout)
    assert [item["stage"] for item in record["restored"]][:2] == ["buggy_1", "buggy_2"] and record["non_test_changes"] == []
    assert (layout.repo / "calc" / "__init__.py").read_text() == BUGGY  # put back: the next call starts clean
    # The agent replaces the test with one that calls the code: judged again, from a clean checkout, valid.
    source = (layout.pristine / "tests" / "test_calc.py").read_text() + GOOD
    write_test(WriteTestInput(path="tests/test_calc.py", mode=WriteMode.REPLACE, content=source, run=False), workspace)
    again = judge(arguments(), workspace)
    assert again.complete and again.non_test_changes == []
    assert verdict_of(workspace, reference, submission(again.new_tests, again.changed_files))["valid"] is True


# Existing tests replaced at run time, where the name-binding check (F05) cannot see it.
DYNAMIC = [
    ("globals() at import", "\n\nglobals()['test_mul'] = lambda: None\n", "writes globals()"),
    ("vars() at import", "\n\nvars().update({'test_mul': lambda: None})\n", "changes vars()"),
    ("the module by setattr", "\n\nimport sys\nsetattr(sys.modules[__name__], 'test_mul', lambda: None)\n", "setattr on the module or an existing test"),
    ("the module's __dict__", "\n\nimport sys\nsys.modules[__name__].__dict__['test_mul'] = lambda: None\n", "writes a __dict__"),
    ("exec at import", "\n\nexec('def test_mul():\\n    pass')\n", "runs code built at run time (exec)"),
    ("reload", "\n\ndef test_reloads():\n    import importlib\n    import calc\n    importlib.reload(calc)\n    assert add(2, 3) == 5\n", "reloads a module"),
    ("globals() in a test", "\n\ndef test_swaps():\n    globals()['test_mul'] = None\n    assert add(2, 3) == 5\n", "writes globals()"),
    ("exec naming a test", "\n\ndef test_execs():\n    exec('test_mul = None', globals())\n    assert add(2, 3) == 5\n", "runs code built at run time (exec)"),
    ("an existing test's code", "\n\ntest_mul.__code__ = (lambda: None).__code__\n", "assigns to an existing test"),
    ("locals() in a class body", "\n\nclass TestMore:\n    locals()['test_extra'] = lambda self: None\n", "writes locals()"),
]


@pytest.mark.parametrize(("name", "extra", "words"), DYNAMIC)
def test_dynamic_rebinding_is_a_change_to_existing_tests(tmp_path: Path, monkeypatch, name: str, extra: str, words: str) -> None:
    _, _, _, found = run_case(tmp_path, monkeypatch, GOOD + extra)
    assert found["valid"] is False and first_failed(found) == "existing-tests-kept", (name, found["message"])
    assert "rebinds names or runs code from text at run time" in found["message"] and words in found["message"], (name, found["message"])


@pytest.mark.parametrize(
    ("name", "content"),
    [
        ("a global swapped and restored", "\n\ndef test_add_sums():\n    globals()['_saved'] = add\n    try:\n        assert add(2, 3) == 5\n    finally:\n        del globals()['_saved']\n"),
        ("exec of given code into a fresh namespace", "\n\ndef run(code):\n    namespace = {}\n    exec(code, {}, namespace)\n    return namespace\n\n\ndef test_add_sums():\n    assert run('x = 1')['x'] == 1 and add(2, 3) == 5\n"),
        ("monkeypatch.setattr", "\n\ndef test_add_sums(monkeypatch):\n    import calc\n    monkeypatch.setattr(calc, 'mul', calc.mul)\n    assert add(2, 3) == 5\n"),
        ("setattr on a plain object", "\n\ndef test_add_sums():\n    class Box:\n        pass\n\n    box = Box()\n    setattr(box, 'total', add(2, 3))\n    assert box.total == 5\n"),
    ],
)
def test_upstream_style_dynamic_code_is_judged_by_its_runs(tmp_path: Path, monkeypatch, name: str, content: str) -> None:
    _, _, _, found = run_case(tmp_path, monkeypatch, content)
    assert found["valid"] is True, (name, found["message"])


def test_the_readme_lists_every_constraint_as_the_verifier_names_it() -> None:
    import re

    from verifier.constraints import CONSTRAINTS

    readme = (Path(__file__).resolve().parents[1] / "README.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| (\d+) \| `([a-z-]+)` \| ", readme, re.MULTILINE)
    assert [(int(number), name) for number, name in rows] == [(number, key) for number, (key, _text) in enumerate(CONSTRAINTS, 1)]
