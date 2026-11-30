"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    READ_SYLLABUS = "read_syllabus"
    SCORE_STUDENTS = "score_students"
    REPORT_GRADES = "report_grades"
    GRADE_ALL = "grade_all"
    CLASS_STATISTICS = "class_statistics"
    LETTER_ON_STANDARD_SCALE = "letter_on_standard_scale"


class Task(Enum):
    FINAL_GRADES = "final-grades"
    READ_SYLLABUS = "read-syllabus"


class Letter(Enum):
    A = "A"
    B = "B"
    C = "C"
    D = "D"
    F = "F"


SYLLABUS = "The syllabus file, relative to the workspace, e.g. inputs/syllabus.json"
GRADEBOOK = "The gradebook file, relative to the workspace, e.g. inputs/gradebook.json"
STUDENT = "The student's name, exactly as the gradebook writes it"
RUN = "The run that scored the gradebook and saved the report, as score_students and report_grades return it: copy it unchanged"
PERCENT6 = (
    "A percentage in points, 0 to 100, as a decimal string truncated to exactly 6 decimals, e.g. "
    '"83.333333": the exact value cut toward zero, never rounded'
)
PERCENT2 = (
    "A percentage in points, 0 to 100, as a decimal string with exactly 2 decimals, e.g. "
    '"89.99": the weighted total rounded half up, ties away from zero'
)
POINTS = 'A number of percentage points as a decimal string, e.g. "10"'
PERCENT6_OR_NONE = (
    "A percentage in points, 0 to 100, as a decimal string truncated to exactly 6 decimals, e.g. "
    '"83.333333": the exact value cut toward zero, never rounded. Null when the student has no item '
    "in the category"
)
SOURCE_HASH = "sha256 over the syllabus and gradebook files the values were read from"


@dataclass
class Category(Output):
    name: Annotated[str, "The category, e.g. quiz, homework or exam"]
    weight: Annotated[str, "Its share of the final grade in percentage points; the categories' weights total 100"]
    drop_lowest: Annotated[int, "How many of its lowest-scoring items to drop, 0 for none"]


@dataclass
class Cutoff(Output):
    letter: Annotated[Letter, "The letter earned at this percentage"]
    minimum: Annotated[str, "The lowest rounded percentage that earns it, as a decimal string"]


@dataclass
class Syllabus(Output):
    course: Annotated[str, "The course the syllabus is for"]
    categories: Annotated[list[Category], "Every category, in the syllabus's order"]
    late_points_per_day: Annotated[str, "Percentage points taken off an item for each day it is late"]
    late_points_max: Annotated[str, "The most percentage points a late item can lose"]
    cutoffs: Annotated[list[Cutoff], "The cutoffs for A, B, C and D, highest first; anything below D is F"]


@dataclass
class SyllabusInput(Output):
    syllabus: Annotated[str, SYLLABUS]


@dataclass
class SyllabusOutput(Output):
    syllabus: Annotated[Syllabus, "The syllabus as the file states it"]
    source_sha256: Annotated[str, "sha256 of the syllabus file"]


@dataclass
class SourceInput(Output):
    syllabus: Annotated[str, SYLLABUS]
    gradebook: Annotated[str, GRADEBOOK]


@dataclass
class CategoryScore(Output):
    name: Annotated[str, "The category"]
    percent: Annotated[str | None, PERCENT6_OR_NONE]
    dropped: Annotated[list[str], "The items dropped by the drop-lowest rule, by name; [] when none was"]
    kept: Annotated[int, "How many of the category's items the percentage is the mean of"]


@dataclass
class StudentScore(Output):
    student: Annotated[str, STUDENT]
    categories: Annotated[list[CategoryScore], "Every syllabus category, in the syllabus's order"]
    incomplete: Annotated[bool, "True when a category has no item at all: the student gets no percentage and no letter"]


@dataclass
class ScoreOutput(Output):
    run: Annotated[str, RUN]
    source_sha256: Annotated[str, SOURCE_HASH]
    students: Annotated[list[StudentScore], "Every student in the gradebook, in its order"]


@dataclass
class Grade(Output):
    student: Annotated[str, STUDENT]
    percent: Annotated[str, PERCENT2]
    letter: Annotated[Letter, "The letter the rounded percentage earns under the syllabus's cutoffs"]


@dataclass
class GradeReportOutput(Output):
    task: Annotated[SourceInput, "The task input, exactly as given"]
    run: Annotated[str, RUN]
    grades: Annotated[list[Grade], "One grade per complete student, in the gradebook's order; [] for none"]
    incomplete: Annotated[list[str], "Every student a category has no item for, in the gradebook's order; [] for none"]


@dataclass
class ReportInput(Output):
    task: Annotated[SourceInput, "The task input, exactly as given"]
    grades: Annotated[list[Grade], "The grades this call reports; an earlier entry for the same student is replaced"]
    incomplete: Annotated[list[str], "The students this call reports as incomplete; [] for none"]


@dataclass
class ReportOutput(Output):
    path: Annotated[str, "The report file, relative to the workspace: reports/<run>/grades.json"]
    covered: Annotated[int, "How many of the gradebook's students the merged report covers so far"]
    complete: Annotated[bool, "Whether every student is covered: then submit the report"]
    report: Annotated[GradeReportOutput, "The merged report so far"]


@dataclass
class KeyOutput(Output):
    source_sha256: Annotated[str, SOURCE_HASH]
    grades: Annotated[list[Grade], "Every complete student's grade, in the gradebook's order"]
    incomplete: Annotated[list[str], "Every incomplete student, in the gradebook's order"]


@dataclass
class StatisticsOutput(Output):
    students: Annotated[int, "How many students the statistics cover"]
    mean: Annotated[str, PERCENT2]
    median: Annotated[str, PERCENT2]
    highest: Annotated[str, PERCENT2]
    lowest: Annotated[str, PERCENT2]


@dataclass
class StandardScaleInput(Output):
    percent: Annotated[str, "A percentage in points, as a decimal string"]


@dataclass
class StandardScaleOutput(Output):
    percent: Annotated[str, "The percentage as given"]
    letter: Annotated[Letter, "Its letter on the common 90/80/70/60 scale, which a syllabus may override"]


TOOLS = {
    Tool.READ_SYLLABUS: (SyllabusInput, SyllabusOutput),
    Tool.SCORE_STUDENTS: (SourceInput, ScoreOutput),
    Tool.REPORT_GRADES: (ReportInput, ReportOutput),
    Tool.GRADE_ALL: (SourceInput, KeyOutput),
    Tool.CLASS_STATISTICS: (SourceInput, StatisticsOutput),
    Tool.LETTER_ON_STANDARD_SCALE: (StandardScaleInput, StandardScaleOutput),
}
TASKS = {
    Task.FINAL_GRADES: (SourceInput, GradeReportOutput),
    Task.READ_SYLLABUS: (SyllabusInput, SyllabusOutput),
}
