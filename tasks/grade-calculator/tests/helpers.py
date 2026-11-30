"""Staging a workspace and running the prescribed path, as the host runs a final-grades task."""

from __future__ import annotations

import shutil
from pathlib import Path

from slimconfig import build_output, plain_output

import verifier
from contract import GradeReportOutput, KeyOutput, ReportInput, SourceInput
from plugin import grade_all, report_grades, score_students

FIXTURES = Path(__file__).resolve().parent / "fixtures"
SYLLABUS = "inputs/syllabus.json"
GRADEBOOK = "inputs/gradebook.json"
# The answers the rules give for fixtures/gradebook.json under fixtures/syllabus.json, derived by
# hand from the task's instructions: see each student's comment in the fixture builder.
GOLD = {
    "Ada": ("90.00", "A"),  # exactly on the A cutoff
    "Ben": ("89.99", "B"),  # just below it
    "Cleo": ("90.00", "A"),  # an exact .xx5 tie, rounded up across the cutoff
    "Dev": ("71.25", "C"),  # an exact tie where half-even would give 71.24
    "Eve": ("79.00", "C"),  # the ungraded quiz counted 0 and dropped
    "Fay": ("70.00", "C"),  # a late penalty floored at 0, exactly on the C cutoff
    "Gus": ("83.00", "B"),  # a late penalty stopped at late_points_max
    "Hana": ("84.00", "B"),  # one quiz, never dropped
    "Jun": ("34.00", "F"),  # below every cutoff
}
# The same gradebook on the strict scale (93/85/77/70): the percentages are the same, because the
# drop rule is the same, and only the letters move.
STRICT = {
    "Ada": ("90.00", "B"),
    "Ben": ("89.99", "B"),
    "Cleo": ("90.00", "B"),
    "Dev": ("71.25", "D"),
    "Eve": ("79.00", "C"),
    "Fay": ("70.00", "D"),
    "Gus": ("83.00", "C"),
    "Hana": ("84.00", "C"),
    "Jun": ("34.00", "F"),
}
# The same gradebook with drop_lowest 0 everywhere: every quiz counts, so the percentages move.
# Cleo is a tie again here, the other way: the exact total is 85.995, the rules give 85.99.
NO_DROP = {
    "Ada": ("86.00", "B"),
    "Ben": ("85.99", "B"),
    "Cleo": ("85.99", "B"),
    "Dev": ("65.25", "D"),
    "Eve": ("70.00", "C"),
    "Fay": ("70.00", "C"),
    "Gus": ("73.00", "C"),
    "Hana": ("84.00", "B"),
    "Jun": ("32.00", "F"),
}
# Every syllabus the ten-student gradebook is graded against, with its hand-derived answers.
SYLLABI = {
    "inputs/syllabus.json": GOLD,
    "inputs/syllabus_strict.json": STRICT,
    "inputs/syllabus_nodrop.json": NO_DROP,
}
INCOMPLETE = ["Ivan"]  # no exam item at all, whatever the syllabus
# The gradebook's own order, which a report keeps: Ivan is ninth, not last.
ORDER = ['Ada', 'Ben', 'Cleo', 'Dev', 'Eve', 'Fay', 'Gus', 'Hana', 'Ivan', 'Jun']


def stage(workspace: Path, *names: str) -> None:
    """Copy fixture files into workspace/inputs/, as a run stages its task's inputs."""
    (workspace / "inputs").mkdir(parents=True, exist_ok=True)
    for name in names:
        shutil.copy(FIXTURES / name, workspace / "inputs" / name)


class Run:
    """One task's workspace: the staged inputs, the tools, and the verdict on what was submitted."""

    def __init__(self, workspace: Path, syllabus: str = SYLLABUS, gradebook: str = GRADEBOOK) -> None:
        self.workspace = workspace
        self.task = {"syllabus": syllabus, "gradebook": gradebook}
        stage(workspace, Path(syllabus).name, Path(gradebook).name)
        self.given = build_output(self.task, SourceInput)
        self.submitted: dict | None = None
        # The host pins the reference before the agent runs, so the answer key is the one taken from
        # the files as they were staged: a test that breaks a file afterwards still has it.
        self.key = build_output(plain_output(grade_all(self.given, self.workspace)), KeyOutput)

    def score(self):
        return score_students(self.given, self.workspace)

    def report(self, grades: list[dict], incomplete: list[str]) -> dict:
        given = build_output({"task": self.task, "grades": grades, "incomplete": incomplete}, ReportInput)
        self.submitted = plain_output(report_grades(given, self.workspace).report)
        return self.submitted

    def gold(self) -> dict:
        """The prescribed path, reported right: score, then one report_grades call with every student."""
        self.score()
        key = self.key
        grades = [{"student": entry.student, "percent": entry.percent, "letter": entry.letter.value} for entry in key.grades]
        return self.report(grades, list(key.incomplete))

    def verdict(self, report: dict | None = None, reference: KeyOutput | None = ...) -> dict:
        found = report if report is not None else self.submitted
        return verifier.verify_task(
            "final-grades",
            self.given,
            build_output(found, GradeReportOutput),
            self.key if reference is ... else reference,
            str(self.workspace),
        )


def failed(verdict: dict) -> list[str]:
    return [entry["id"] for entry in verdict["details"]["constraints"] if entry["ok"] is False]


def unchecked(verdict: dict) -> list[str]:
    return [entry["id"] for entry in verdict["details"]["constraints"] if entry["ok"] is None]
