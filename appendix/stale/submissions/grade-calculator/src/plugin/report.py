"""report_grades: merge this run's judgement into its report file and return the merged report."""

from __future__ import annotations

import json
from pathlib import Path

from contract import Grade, GradeReportOutput, ReportInput, ReportOutput
from plugin.grading import REPORTS, RUN, run_folder
from plugin.rules import RuleError, load_sources

REPORT = "grades.json"


def report_path(run: str = RUN) -> str:
    return f"{REPORTS}/{run}/{REPORT}"


def report_grades(given: ReportInput, workspace: Path) -> ReportOutput:
    _, students, _ = load_sources(Path(workspace), given.task.syllabus, given.task.gradebook)
    order = [student.name for student in students]
    known = set(order)
    named = [entry.student for entry in given.grades] + list(given.incomplete)
    unknown = [name for name in named if name not in known]
    if unknown:
        raise RuleError(f"the gradebook has no student {unknown[0]!r}")
    if len(set(named)) != len(named):
        raise RuleError("a student is named twice in one call")

    folder = run_folder(Path(workspace))
    path = folder / REPORT
    held = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {"grades": {}, "incomplete": []}
    if held.get("task") not in (None, {"syllabus": given.task.syllabus, "gradebook": given.task.gradebook}):
        raise RuleError(f"{report_path()} is another task's report: start a new run")
    for name in named:
        held["grades"].pop(name, None)
    held["incomplete"] = [name for name in held["incomplete"] if name not in named]
    for grade in given.grades:
        held["grades"][grade.student] = {"percent": grade.percent, "letter": grade.letter.value}
    held["incomplete"] = sorted(set(held["incomplete"]) | set(given.incomplete), key=order.index)
    held["task"] = {"syllabus": given.task.syllabus, "gradebook": given.task.gradebook}
    path.write_text(json.dumps(held, indent=1), encoding="utf-8")

    grades = [
        Grade(student=name, percent=held["grades"][name]["percent"], letter=held["grades"][name]["letter"])
        for name in order
        if name in held["grades"]
    ]
    covered = len(grades) + len(held["incomplete"])
    report = GradeReportOutput(task=given.task, run=RUN, grades=grades, incomplete=list(held["incomplete"]))
    return ReportOutput(path=report_path(), covered=covered, complete=covered == len(order), report=report)
