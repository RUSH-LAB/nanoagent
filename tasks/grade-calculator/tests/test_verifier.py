"""The final-grades verdict: a gold run holds every constraint, and each one fails on its own case
with its own message; plus the per-call checks and the read-syllabus task's verdict.

The cases are the five a verifier has to decide: a correct report, a wrong one, a missing one, a
malformed one, and the boundaries where the rounding rule and the cutoffs part ways.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest
from helpers import GOLD, GRADEBOOK, INCOMPLETE, SYLLABI, SYLLABUS, Run, failed, stage
from slimconfig import build_output, plain_output

import verifier
from contract import (
    Grade,
    KeyOutput,
    ScoreOutput,
    StandardScaleInput,
    StandardScaleOutput,
    SyllabusInput,
    SyllabusOutput,
)
from plugin import letter_on_standard_scale, read_syllabus
from plugin.grading import RUN
from verifier.task import TEXT

CONSTRAINTS = len(TEXT)


# ----- Correct -----


@pytest.mark.parametrize("syllabus", list(SYLLABI), ids=[name.removeprefix("inputs/").removesuffix(".json") for name in SYLLABI])
def test_a_gold_run_holds_every_constraint(tmp_path: Path, syllabus: str) -> None:
    """The three syllabi the gradebook is graded against: the standard scale, a strict scale whose
    cutoffs are not 90/80/70/60, and one that drops no quiz at all."""
    run = Run(tmp_path, syllabus=syllabus)
    run.gold()
    found = run.verdict()
    assert found["valid"], found["message"]
    assert found["score"] == 1.0 and found["message"].startswith(f"All {CONSTRAINTS} checks hold")
    assert [entry["ok"] for entry in found["details"]["constraints"]] == [True] * CONSTRAINTS
    assert len(json.dumps(found)) < 8000, "the verdict lands in the chat's context: keep it small"


@pytest.mark.parametrize("syllabus", list(SYLLABI), ids=[name.removeprefix("inputs/").removesuffix(".json") for name in SYLLABI])
def test_the_gold_report_is_the_hand_derived_answer(tmp_path: Path, syllabus: str) -> None:
    """The fixtures' answers are derived from the instructions by hand, not from the plugin."""
    report = Run(tmp_path, syllabus=syllabus).gold()
    assert {entry["student"]: (entry["percent"], entry["letter"]) for entry in report["grades"]} == SYLLABI[syllabus]
    assert report["incomplete"] == INCOMPLETE


def test_the_syllabus_decides_the_letter_for_the_same_percentage(tmp_path: Path) -> None:
    """90.00 is an A on the standard scale and a B on the strict one; dropping no quiz moves Ada's
    percentage itself, from 90.00 to 86.00."""
    assert GOLD["Ada"] == ("90.00", "A")
    assert SYLLABI["inputs/syllabus_strict.json"]["Ada"] == ("90.00", "B")
    assert SYLLABI["inputs/syllabus_nodrop.json"]["Ada"] == ("86.00", "B")


# ----- Wrong -----


def test_a_wrong_percentage_fails_percent_exact_and_costs_one_student(tmp_path: Path) -> None:
    run = Run(tmp_path)
    run.gold()
    key = run.key
    grades = [{"student": e.student, "percent": e.percent, "letter": e.letter.value} for e in key.grades]
    grades[1] = {**grades[1], "percent": "89.98"}
    run.report(grades, list(key.incomplete))
    found = run.verdict()
    assert failed(found) == ["percent-exact"]
    assert "Ben's percentage is reported as 89.98, but the rules give 89.99" in found["message"]
    assert found["score"] == pytest.approx(9 / 10)


def test_a_wrong_letter_fails_letter_exact(tmp_path: Path) -> None:
    run = Run(tmp_path)
    run.gold()
    key = run.key
    grades = [{"student": e.student, "percent": e.percent, "letter": e.letter.value} for e in key.grades]
    grades[0] = {**grades[0], "letter": "B"}
    run.report(grades, list(key.incomplete))
    found = run.verdict()
    assert failed(found) == ["letter-exact"]
    assert "Ada is reported B with 90.00, which earns A under this syllabus" in found["message"]


def test_the_standard_scale_letter_fails_under_a_syllabus_that_overrides_it(tmp_path: Path) -> None:
    """The letter_on_standard_scale distractor is right about its own scale and wrong for this course."""
    run = Run(tmp_path, syllabus="inputs/syllabus_strict.json")
    run.gold()
    key = run.key
    grades = []
    for entry in key.grades:
        standard = letter_on_standard_scale(build_output({"percent": entry.percent}, StandardScaleInput), tmp_path)
        grades.append({"student": entry.student, "percent": entry.percent, "letter": standard.letter.value})
    run.report(grades, list(key.incomplete))
    found = run.verdict()
    assert failed(found) == ["letter-exact"]
    assert "Ada is reported A with 90.00, which earns B under this syllabus" in found["message"]


def test_a_student_graded_instead_of_reported_incomplete_fails_incomplete_exact(tmp_path: Path) -> None:
    run = Run(tmp_path)
    run.gold()
    key = run.key
    grades = [{"student": e.student, "percent": e.percent, "letter": e.letter.value} for e in key.grades]
    grades.append({"student": "Ivan", "percent": "88.00", "letter": "B"})
    run.report(grades, [])
    found = run.verdict()
    assert "incomplete-exact" in failed(found)
    assert "Ivan has no item in a category, so they are incomplete and gets no grade" in found["message"] or "Ivan" in found["message"]


def test_a_submission_that_is_not_the_saved_report_fails_submitted_as_saved(tmp_path: Path) -> None:
    run = Run(tmp_path)
    report = run.gold()
    found = run.verdict({**report, "grades": report["grades"][1:]})
    assert failed(found)[0] == "submitted-as-saved" and found["score"] == 0.0


def test_a_submission_for_another_task_fails_submitted_task(tmp_path: Path) -> None:
    run = Run(tmp_path)
    report = run.gold()
    other = {**report, "task": {"syllabus": "inputs/syllabus_strict.json", "gradebook": GRADEBOOK}}
    found = run.verdict(other)
    assert "submitted-task" in failed(found) and found["score"] == 0.0


def test_an_answer_key_that_breaks_the_rules_fails_answer_key_right(tmp_path: Path) -> None:
    run = Run(tmp_path)
    report = run.gold()
    key = plain_output(run.key)
    key["grades"][0] = {**key["grades"][0], "percent": "91.00"}
    found = run.verdict(report, reference=build_output(key, KeyOutput))
    assert failed(found)[0] == "answer-key-right" and found["score"] == 0.0
    assert "The answer key says" in found["message"]


# ----- Missing -----


def test_no_answer_key_fails_first_and_scores_zero(tmp_path: Path) -> None:
    run = Run(tmp_path)
    report = run.gold()
    found = run.verdict(report, reference=None)
    assert failed(found)[0] == "answer-key" and found["score"] == 0.0
    assert "grade_all never read" in found["message"]


def test_a_report_without_score_students_fails_scored(tmp_path: Path) -> None:
    """The grades are right, but nothing in the run shows the agent ever read the files."""
    run = Run(tmp_path)
    run.gold()
    (tmp_path / "reports" / RUN / "scores.json").unlink()
    found = run.verdict()
    assert failed(found) == ["scored"] and found["score"] == 0.0
    assert "never read the files in run" in found["message"]
    assert found["details"]["right"] == 10, "the grades are still judged, and still right"


def test_no_saved_report_fails_report_saved(tmp_path: Path) -> None:
    run = Run(tmp_path)
    report = run.gold()
    (tmp_path / "reports" / RUN / "grades.json").unlink()
    found = run.verdict(report)
    assert failed(found)[0] == "report-saved" and found["score"] == 0.0


def test_a_missing_student_fails_all_students(tmp_path: Path) -> None:
    run = Run(tmp_path)
    key = run.key
    run.score()
    grades = [{"student": e.student, "percent": e.percent, "letter": e.letter.value} for e in key.grades][:-1]
    run.report(grades, list(key.incomplete))
    found = run.verdict()
    assert failed(found) == ["all-students"]
    assert "1 of the 10 students is not reported (Jun)" in found["message"]
    assert found["score"] == pytest.approx(9 / 10)


def test_a_missing_source_file_fails_sources(tmp_path: Path) -> None:
    run = Run(tmp_path)
    report = run.gold()
    (tmp_path / "inputs" / "gradebook.json").unlink()
    found = run.verdict(report)
    assert "sources" in failed(found) and found["score"] == 0.0
    assert "No file at inputs/gradebook.json" in found["message"]


# ----- Malformed -----


def test_a_percentage_with_one_decimal_fails_submitted_shape(tmp_path: Path) -> None:
    run = Run(tmp_path)
    report = run.gold()
    broken = copy.deepcopy(report)
    broken["grades"][0]["percent"] = "90.0"
    found = run.verdict(broken)
    assert failed(found) == ["submitted-shape"] and found["score"] == 0.0
    assert "it must be a decimal string with 2 decimals" in found["message"]


def test_a_percentage_that_is_not_a_string_never_reaches_the_verifier() -> None:
    """Why there is no malformed-float case: the contract's type check refuses it first, so the
    verifier is never asked about a value of the wrong type."""
    with pytest.raises(ValueError, match="not a str"):
        build_output({"student": "Ada", "percent": 90.0, "letter": "A"}, Grade)


def test_an_unknown_or_repeated_student_fails_submitted_shape(tmp_path: Path) -> None:
    run = Run(tmp_path)
    report = run.gold()
    unknown = copy.deepcopy(report)
    unknown["grades"].append({"student": "Nobody", "percent": "50.00", "letter": "F"})
    found = run.verdict(unknown)
    assert failed(found) == ["submitted-shape"] and "'Nobody' is not a student in the gradebook" in found["message"]
    twice = copy.deepcopy(report)
    twice["grades"].append(dict(twice["grades"][0]))
    found = run.verdict(twice)
    assert failed(found) == ["submitted-shape"] and "'Ada' is reported twice" in found["message"]


@pytest.mark.parametrize(("run_token", "words"), [("../..", "is not a run token"), ("", "is not a run token"), ("0" * 16, "has no run")])
def test_a_run_that_is_not_this_workspace_s_fails_this_run(tmp_path: Path, run_token: str, words: str) -> None:
    run = Run(tmp_path)
    report = run.gold()
    found = run.verdict({**report, "run": run_token})
    assert failed(found)[0] == "this-run" and words in found["message"] and found["score"] == 0.0


def test_a_syllabus_whose_weights_do_not_total_100_fails_sources(tmp_path: Path) -> None:
    run = Run(tmp_path)
    report = run.gold()
    path = tmp_path / "inputs" / "syllabus.json"
    broken = json.loads(path.read_text())
    broken["categories"][0]["weight"] = "27"
    path.write_text(json.dumps(broken))
    found = run.verdict(report)
    assert "sources" in failed(found) and "weights total 97, not 100" in found["message"]


@pytest.mark.parametrize(
    "grades",
    [{"Ada": "oops"}, {"Ada": {}}, {"Ada": {"percent": "90.00"}}, {"Ada": {"percent": 90.0, "letter": "A"}}],
)
def test_a_hand_edited_report_entry_is_a_verdict_not_a_crash(tmp_path: Path, grades: dict) -> None:
    """The run's files sit in the member's folder and can be edited between the run and the verdict.
    Whatever they hold, verify_task returns a verdict and never raises."""
    run = Run(tmp_path)
    report = run.gold()
    (tmp_path / "reports" / RUN / "grades.json").write_text(json.dumps({"task": run.task, "grades": grades, "incomplete": []}))
    found = run.verdict(report)
    assert isinstance(found["valid"], bool) and 0.0 <= found["score"] <= 1.0
    assert failed(found)[0] == "report-saved" and "must hold a percent and a letter" in found["message"]


def test_an_incomplete_entry_that_is_not_a_name_is_a_verdict_not_a_crash(tmp_path: Path) -> None:
    run = Run(tmp_path)
    report = run.gold()
    (tmp_path / "reports" / RUN / "grades.json").write_text(
        json.dumps({"task": run.task, "grades": {}, "incomplete": [{"student": "Ivan"}]})
    )
    found = run.verdict(report)
    assert failed(found)[0] == "report-saved" and "every incomplete entry is a student's name" in found["message"]


def test_an_altered_report_file_fails_report_saved(tmp_path: Path) -> None:
    run = Run(tmp_path)
    report = run.gold()
    (tmp_path / "reports" / RUN / "grades.json").write_text("not json")
    found = run.verdict(report)
    assert failed(found)[0] == "report-saved" and "not JSON" in found["message"]


def test_an_edited_report_file_always_gives_a_verdict(tmp_path: Path) -> None:
    """600 mutations of the saved report: one field, at any depth, replaced by an odd JSON value or
    dropped. Every one is a verdict; none is an exception."""
    import random

    run = Run(tmp_path)
    report = run.gold()
    path = tmp_path / "reports" / RUN / "grades.json"
    good = json.loads(path.read_text())
    odd = [None, 0, -1, 1e308, "", "x", [], {}, [1], {"a": 1}, True, "../..", "90", 90.0]
    randomly = random.Random(5)
    for _ in range(600):
        broken = json.loads(json.dumps(good))
        target = randomly.choice(["task", "grades", "incomplete", "entry", "drop"])
        if target == "entry" and broken["grades"]:
            key = randomly.choice(list(broken["grades"]))
            field = randomly.choice(["percent", "letter", "whole"])
            broken["grades"][key] = randomly.choice(odd) if field == "whole" else {**broken["grades"][key], field: randomly.choice(odd)}
        elif target == "drop":
            broken.pop(randomly.choice(list(broken)), None)
        else:
            broken[target] = randomly.choice(odd)
        path.write_text(json.dumps(broken))
        found = run.verdict(report)
        assert isinstance(found["valid"], bool) and 0.0 <= found["score"] <= 1.0, broken


# ----- Boundary -----


def test_the_truncated_category_values_decide_the_grade_at_a_tie(tmp_path: Path) -> None:
    """The exact weighted total is 89.995, which would round to 90.00 and earn an A. The rules build
    it from the 6-decimal cut category values, so it is 89.9949998 -> 89.99, a B. A verifier that
    kept exact fractions here would mark the right answer wrong."""
    run = Run(tmp_path, syllabus="inputs/syllabus_truncation.json", gradebook="inputs/gradebook_truncation.json")
    scores = run.score()
    assert [entry.percent for entry in scores.students[0].categories] == ["83.333333", "83.333333", "99.987500"]
    report = run.gold()
    assert report["grades"] == [{"student": "Tess", "percent": "89.99", "letter": "B"}]
    assert run.verdict()["valid"]
    exact = {**report, "grades": [{"student": "Tess", "percent": "90.00", "letter": "A"}]}
    found = run.verdict(exact)
    assert "percent-exact" in failed(found)


def test_a_value_exactly_on_a_cutoff_earns_that_letter(tmp_path: Path) -> None:
    report = Run(tmp_path).gold()
    by_student = {entry["student"]: (entry["percent"], entry["letter"]) for entry in report["grades"]}
    assert by_student["Ada"] == ("90.00", "A"), "90.00 reaches the A cutoff of 90"
    assert by_student["Fay"] == ("70.00", "C"), "70.00 reaches the C cutoff of 70"
    assert by_student["Ben"] == ("89.99", "B"), "a hundredth below it is a B"


def test_a_tie_rounds_away_from_zero_and_the_letter_follows_the_rounded_value(tmp_path: Path) -> None:
    """Cleo's exact total is 89.995: half up gives 90.00 and an A, half even would give the same, but
    truncating would give 89.99 and a B. Dev's 71.245 parts half up (71.25) from half even (71.24)."""
    report = Run(tmp_path).gold()
    by_student = {entry["student"]: (entry["percent"], entry["letter"]) for entry in report["grades"]}
    assert by_student["Cleo"] == ("90.00", "A")
    assert by_student["Dev"] == ("71.25", "C")


def test_the_last_item_of_a_category_is_never_dropped(tmp_path: Path) -> None:
    run = Run(tmp_path)
    scores = run.score()
    hana = next(entry for entry in scores.students if entry.student == "Hana")
    quiz = next(entry for entry in hana.categories if entry.name == "quiz")
    assert quiz.dropped == [] and quiz.kept == 1 and quiz.percent == "60.000000"


def test_an_ungraded_item_counts_zero_and_is_the_one_dropped(tmp_path: Path) -> None:
    run = Run(tmp_path)
    scores = run.score()
    eve = next(entry for entry in scores.students if entry.student == "Eve")
    quiz = next(entry for entry in eve.categories if entry.name == "quiz")
    assert quiz.dropped == ["q3"] and quiz.percent == "90.000000"


def test_a_late_penalty_floors_at_zero_and_stops_at_the_maximum(tmp_path: Path) -> None:
    run = Run(tmp_path)
    scores = run.score()
    by_student = {entry.student: {score.name: score.percent for score in entry.categories} for entry in scores.students}
    assert by_student["Fay"]["homework"] == "0.000000", "10% three days late loses 30 points and floors at 0"
    assert by_student["Gus"]["homework"] == "70.000000", "100% five days late loses 30, not 50"


# ----- The per-call checks -----


def test_every_tool_has_both_checks_on_its_module(tmp_path: Path) -> None:
    """NanoAgent calls verify_input and verify_output on every tool call, so every Tool must resolve
    to a module that exposes both. A shared check reached by an aliased import would pass the unit
    tests and still fail the moment the host called it."""
    from contract import Tool

    assert set(verifier.TOOLS) == set(Tool), "every contract.Tool needs an entry"
    for tool in Tool:
        module = verifier.TOOLS[tool]
        for name in ("verify_input", "verify_output"):
            found = module.__dict__.get(name)
            assert callable(found), f"{tool.value}: {module.__name__} has no {name}"


def test_verify_input_answers_for_every_tool(tmp_path: Path) -> None:
    """Each tool's verify_input, called the way the host calls it, on a valid input."""
    run = Run(tmp_path)
    from contract import ReportInput, Tool

    valid = {
        Tool.READ_SYLLABUS: build_output({"syllabus": SYLLABUS}, SyllabusInput),
        Tool.SCORE_STUDENTS: run.given,
        Tool.GRADE_ALL: run.given,
        Tool.CLASS_STATISTICS: run.given,
        Tool.REPORT_GRADES: build_output({"task": run.task, "grades": [], "incomplete": []}, ReportInput),
        Tool.LETTER_ON_STANDARD_SCALE: build_output({"percent": "90.00"}, StandardScaleInput),
    }
    for tool, value in valid.items():
        found = verifier.verify_input(tool.value, value)
        assert found["valid"] is True, (tool.value, found["message"])


def test_verify_output_recomputes_every_category_percentage(tmp_path: Path) -> None:
    run = Run(tmp_path)
    scores = plain_output(run.score())
    assert verifier.verify_output("score_students", run.given, build_output(scores, ScoreOutput), str(tmp_path))["valid"]
    changed = copy.deepcopy(scores)
    changed["students"][0]["categories"][0]["percent"] = "90.000001"
    found = verifier.verify_output("score_students", run.given, build_output(changed, ScoreOutput), str(tmp_path))
    assert not found["valid"] and "Ada/quiz reads 90.000001, not 90.000000" in found["message"]


def test_verify_output_refuses_an_answer_key_that_does_not_follow_the_rules(tmp_path: Path) -> None:
    run = Run(tmp_path)
    key = plain_output(run.key)
    assert verifier.verify_output("grade_all", run.given, build_output(key, KeyOutput), str(tmp_path))["valid"]
    key["grades"][0] = {**key["grades"][0], "letter": "B"}
    found = verifier.verify_output("grade_all", run.given, build_output(key, KeyOutput), str(tmp_path))
    assert not found["valid"] and "Ada reads B, not A" in found["message"]


def test_verify_input_refuses_a_malformed_report_call(tmp_path: Path) -> None:
    run = Run(tmp_path)
    from contract import ReportInput

    call = {"task": run.task, "grades": [{"student": "Ada", "percent": "90.0", "letter": "A"}], "incomplete": []}
    found = verifier.verify_input("report_grades", build_output(call, ReportInput))
    assert not found["valid"] and "2 decimals" in found["message"]
    twice = {"task": run.task, "grades": [{"student": "Ada", "percent": "90.00", "letter": "A"}], "incomplete": ["Ada"]}
    assert not verifier.verify_input("report_grades", build_output(twice, ReportInput))["valid"]


def test_the_standard_scale_tool_is_checked_against_its_own_scale(tmp_path: Path) -> None:
    given = build_output({"percent": "90.00"}, StandardScaleInput)
    answer = letter_on_standard_scale(given, tmp_path)
    assert answer.letter.value == "A"
    assert verifier.verify_output("letter_on_standard_scale", given, answer, str(tmp_path))["valid"]
    wrong = build_output({"percent": "90.00", "letter": "B"}, StandardScaleOutput)
    found = verifier.verify_output("letter_on_standard_scale", given, wrong, str(tmp_path))
    assert not found["valid"] and "is A on the standard scale, not B" in found["message"]


# ----- The read-syllabus task -----


def test_the_read_syllabus_task_verdict(tmp_path: Path) -> None:
    stage(tmp_path, "syllabus.json")
    given = build_output({"syllabus": SYLLABUS}, SyllabusInput)
    answer = read_syllabus(given, tmp_path)
    found = verifier.verify_task("read-syllabus", given, answer, None, str(tmp_path))
    assert found["valid"] and found["score"] == 1.0
    wrong = plain_output(answer)
    wrong["syllabus"]["categories"][0]["weight"] = "40"
    found = verifier.verify_task("read-syllabus", given, build_output(wrong, SyllabusOutput), None, str(tmp_path))
    assert not found["valid"] and found["score"] == 0.0
    assert "reads weight 40 drop_lowest 1, not the file's" in found["message"]


# ----- The verdict's own shape -----


def test_every_verdict_entry_has_the_same_keys_and_says_why(tmp_path: Path) -> None:
    run = Run(tmp_path)
    report = run.gold()
    broken = copy.deepcopy(report)
    broken["grades"][0]["percent"] = "88.00"
    for found in (run.verdict(report), run.verdict(broken), run.verdict({**report, "run": "0" * 16})):
        entries = found["details"]["constraints"]
        order = [entry["id"] for entry in entries]
        assert order == list(TEXT)
        for position, entry in enumerate(entries):
            assert set(entry) == {"id", "constraint", "ok", "expected", "actual", "message"}
            assert (entry["message"] == "") == (entry["ok"] is True)
            if entry["ok"] is None:
                blocking = entry["message"].removeprefix("Not checked: ").removesuffix(" did not hold.").split(" and ")
                assert all(name in order[:position] for name in blocking), entry
        wrong = [entry for entry in entries if entry["ok"] is False]
        if wrong:
            more = f" (+{len(wrong) - 1} more)" if len(wrong) > 1 else ""
            assert found["message"] == f"{wrong[0]['id']}: {wrong[0]['message'].removesuffix('.')}{more}"


def test_the_readme_lists_every_constraint_as_the_verifier_names_it() -> None:
    import re

    readme = (Path(__file__).resolve().parents[1] / "README.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| (\d+) \| `([a-z-]+)` \| ([^|]+) \|", readme, re.MULTILINE)
    assert [(int(number), name, text.strip()) for number, name, text in rows] == [(number, *entry) for number, entry in enumerate(TEXT.items(), 1)]
