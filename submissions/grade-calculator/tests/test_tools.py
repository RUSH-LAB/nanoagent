"""The tools as the agent and the host call them: what they return, what they write, and that each
one raises rather than returning a made-up value."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from helpers import GOLD, GRADEBOOK, INCOMPLETE, ORDER, SYLLABUS, Run, stage
from slimconfig import build_output

from contract import ReportInput, SourceInput, StandardScaleInput, SyllabusInput
from plugin import class_statistics, grade_all, letter_on_standard_scale, read_syllabus, report_grades, score_students
from plugin.grading import RUN
from plugin.rules import RuleError


def test_read_syllabus_states_the_file(tmp_path: Path) -> None:
    stage(tmp_path, "syllabus.json")
    found = read_syllabus(build_output({"syllabus": SYLLABUS}, SyllabusInput), tmp_path)
    assert [entry.name for entry in found.syllabus.categories] == ["quiz", "homework", "exam"]
    assert [entry.weight for entry in found.syllabus.categories] == ["30", "30", "40"]
    assert [(entry.letter.value, entry.minimum) for entry in found.syllabus.cutoffs] == [("A", "90"), ("B", "80"), ("C", "70"), ("D", "60")]
    assert found.syllabus.late_points_per_day == "10" and found.syllabus.late_points_max == "30"


def test_score_students_leaves_a_receipt_naming_its_run(tmp_path: Path) -> None:
    run = Run(tmp_path)
    found = run.score()
    assert found.run == RUN and [entry.student for entry in found.students] == ORDER
    receipt = json.loads((tmp_path / "reports" / RUN / "scores.json").read_text())
    assert receipt["run"] == RUN and receipt["source_sha256"] == found.source_sha256
    assert json.loads((tmp_path / "reports" / RUN / "run.json").read_text()) == {"run": RUN}


def test_grade_all_matches_the_hand_derived_answers(tmp_path: Path) -> None:
    run = Run(tmp_path)
    key = run.key
    assert {entry.student: (entry.percent, entry.letter.value) for entry in key.grades} == GOLD
    assert list(key.incomplete) == INCOMPLETE


def test_report_grades_merges_two_calls_and_reports_completeness(tmp_path: Path) -> None:
    run = Run(tmp_path)
    run.score()
    key = run.key
    grades = [{"student": e.student, "percent": e.percent, "letter": e.letter.value} for e in key.grades]
    first = report_grades(build_output({"task": run.task, "grades": grades[:4], "incomplete": []}, ReportInput), tmp_path)
    assert first.covered == 4 and first.complete is False
    second = report_grades(
        build_output({"task": run.task, "grades": grades[4:], "incomplete": list(key.incomplete)}, ReportInput), tmp_path
    )
    assert second.covered == 10 and second.complete is True
    assert [entry.student for entry in second.report.grades] == list(GOLD), "the gradebook's order, not the calls'"


def test_report_grades_replaces_an_earlier_entry_for_the_same_student(tmp_path: Path) -> None:
    run = Run(tmp_path)
    run.score()
    wrong = [{"student": "Ada", "percent": "10.00", "letter": "F"}]
    report_grades(build_output({"task": run.task, "grades": wrong, "incomplete": []}, ReportInput), tmp_path)
    right = [{"student": "Ada", "percent": "90.00", "letter": "A"}]
    found = report_grades(build_output({"task": run.task, "grades": right, "incomplete": []}, ReportInput), tmp_path)
    assert found.covered == 1 and found.report.grades[0].percent == "90.00"


def test_class_statistics_covers_only_the_graded_students(tmp_path: Path) -> None:
    run = Run(tmp_path)
    found = class_statistics(run.given, tmp_path)
    assert found.students == 9, "Ivan is incomplete and has no percentage"
    assert found.highest == "90.00" and found.lowest == "34.00"


@pytest.mark.parametrize(("percent", "letter"), [("90.00", "A"), ("89.99", "B"), ("60.00", "D"), ("59.99", "F")])
def test_letter_on_standard_scale_answers_for_its_own_scale(tmp_path: Path, percent: str, letter: str) -> None:
    found = letter_on_standard_scale(build_output({"percent": percent}, StandardScaleInput), tmp_path)
    assert found.letter.value == letter and found.percent == percent


def test_every_tool_raises_rather_than_returning_a_partial_value(tmp_path: Path) -> None:
    stage(tmp_path, "syllabus.json", "gradebook.json")
    missing = build_output({"syllabus": SYLLABUS, "gradebook": "inputs/nothing.json"}, SourceInput)
    for tool in (score_students, grade_all, class_statistics):
        with pytest.raises(RuleError, match="no file at"):
            tool(missing, tmp_path)
    with pytest.raises(RuleError, match="inside the workspace"):
        read_syllabus(build_output({"syllabus": "../escape.json"}, SyllabusInput), tmp_path)
    with pytest.raises(RuleError, match="0 to 100"):
        letter_on_standard_scale(build_output({"percent": "101"}, StandardScaleInput), tmp_path)
    run = Run(tmp_path)
    unknown = {"task": run.task, "grades": [{"student": "Nobody", "percent": "90.00", "letter": "A"}], "incomplete": []}
    with pytest.raises(RuleError, match="no student"):
        report_grades(build_output(unknown, ReportInput), tmp_path)


def test_a_gradebook_naming_a_category_the_syllabus_does_not_is_refused(tmp_path: Path) -> None:
    stage(tmp_path, "syllabus.json", "gradebook.json")
    path = tmp_path / "inputs" / "gradebook.json"
    book = json.loads(path.read_text())
    book["students"][0]["items"][0]["category"] = "lab"
    path.write_text(json.dumps(book))
    with pytest.raises(RuleError, match="one of the syllabus's categories"):
        score_students(build_output({"syllabus": SYLLABUS, "gradebook": GRADEBOOK}, SourceInput), tmp_path)
