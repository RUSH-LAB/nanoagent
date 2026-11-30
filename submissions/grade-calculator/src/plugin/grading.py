"""The tools that read the files: read_syllabus, score_students, grade_all and class_statistics.

``score_students`` and ``grade_all`` both build every category percentage with
:func:`plugin.rules.category_percent` and every final percentage from those cut values with
:func:`plugin.rules.final_percent`, so the answer key always agrees with what the agent is shown.
"""

from __future__ import annotations

import json
import secrets
from pathlib import Path

from contract import (
    CategoryScore,
    Grade,
    KeyOutput,
    ScoreOutput,
    SourceInput,
    StatisticsOutput,
    StudentScore,
    SyllabusInput,
    SyllabusOutput,
)
from plugin.rules import (
    RuleError,
    category_percent,
    final_percent,
    letter_for,
    load_sources,
    read_text,
    round_half_up,
    sha256_text,
)

# One token per plugin process: every file a run writes lands under reports/<RUN>/.
RUN = secrets.token_hex(8)
REPORTS = "reports"
MARKER = "run.json"
RECEIPT = "scores.json"


def run_folder(workspace: Path, run: str = RUN) -> Path:
    """The run's folder, made with its marker the first time a tool writes."""
    folder = Path(workspace) / REPORTS / run
    folder.mkdir(parents=True, exist_ok=True)
    marker = folder / MARKER
    if not marker.is_file():
        marker.write_text(json.dumps({"run": run}), encoding="utf-8")
    return folder


def scored(given: SourceInput, workspace: Path) -> tuple[list[StudentScore], str]:
    """Every student's category percentages, cut, and whether a category has no item for them."""
    syllabus, students, source = load_sources(Path(workspace), given.syllabus, given.gradebook)
    made = []
    for student in students:
        categories = []
        for category in syllabus.categories:
            percent, dropped, kept = category_percent(student, category, syllabus)
            categories.append(
                CategoryScore(name=category.name, percent=None if percent is None else str(percent), dropped=dropped, kept=kept)
            )
        incomplete = any(entry.percent is None for entry in categories)
        made.append(StudentScore(student=student.name, categories=categories, incomplete=incomplete))
    return made, source


def graded(given: SourceInput, workspace: Path) -> tuple[list[Grade], list[str], str]:
    """Every complete student's final percentage and letter, from the same cut category values."""
    from decimal import Decimal

    syllabus, _, _ = load_sources(Path(workspace), given.syllabus, given.gradebook)
    students, source = scored(given, workspace)
    grades, incomplete = [], []
    for student in students:
        if student.incomplete:
            incomplete.append(student.student)
            continue
        percent = final_percent([Decimal(entry.percent) for entry in student.categories], syllabus)
        grades.append(Grade(student=student.student, percent=str(percent), letter=letter_for(percent, syllabus)))
    return grades, incomplete, source


def read_syllabus(given: SyllabusInput, workspace: Path) -> SyllabusOutput:
    from plugin.rules import read_syllabus_data

    text = read_text(Path(workspace), given.syllabus)
    try:
        syllabus = read_syllabus_data(json.loads(text))
    except json.JSONDecodeError as error:
        raise RuleError(f"{given.syllabus} is not JSON: {error}") from error
    return SyllabusOutput(syllabus=syllabus, source_sha256=sha256_text(text))


def score_students(given: SourceInput, workspace: Path) -> ScoreOutput:
    students, source = scored(given, workspace)
    output = ScoreOutput(run=RUN, source_sha256=source, students=students)
    receipt = {
        "run": RUN,
        "source_sha256": source,
        "syllabus": given.syllabus,
        "gradebook": given.gradebook,
        "students": [
            {
                "student": student.student,
                "incomplete": student.incomplete,
                "categories": [
                    {"name": entry.name, "percent": entry.percent, "dropped": entry.dropped, "kept": entry.kept}
                    for entry in student.categories
                ],
            }
            for student in students
        ],
    }
    (run_folder(Path(workspace)) / RECEIPT).write_text(json.dumps(receipt, indent=1), encoding="utf-8")
    return output


def grade_all(given: SourceInput, workspace: Path) -> KeyOutput:
    grades, incomplete, source = graded(given, workspace)
    return KeyOutput(source_sha256=source, grades=grades, incomplete=incomplete)


def class_statistics(given: SourceInput, workspace: Path) -> StatisticsOutput:
    from fractions import Fraction

    grades, _, _ = graded(given, workspace)
    if not grades:
        raise RuleError("no student has a grade: the statistics would cover nobody")
    values = sorted(Fraction(entry.percent) for entry in grades)
    middle, odd = divmod(len(values), 2)
    median = values[middle] if odd else (values[middle - 1] + values[middle]) / 2
    return StatisticsOutput(
        students=len(values),
        mean=str(round_half_up(sum(values, Fraction(0)) / len(values))),
        median=str(round_half_up(median)),
        highest=str(round_half_up(values[-1])),
        lowest=str(round_half_up(values[0])),
    )
