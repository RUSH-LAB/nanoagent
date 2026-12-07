"""The student's contract.py, cut to the types the copied solver uses; slimconfig's Output is a plain base."""

from dataclasses import dataclass
from typing import Annotated


class Output:
    """slimconfig's Output base, which only adds JSON Schema and building: a plain base here."""


COURSE = "A course code: four capital letters, a space and three digits, e.g. COMP 182"


SECTION_ID = "A section id: the course code, a dash and three digits, e.g. COMP 182-001"


COMPLETED = "The course codes the student has already passed"


MAX_CREDITS = "The most credit hours the student may take, inclusive"


DAYS = "The days it meets, from M T W R F (R is Thursday), e.g. MWF"


CLOCK = "HH:MM, 24-hour"


@dataclass
class Section(Output):
    section_id: Annotated[str, SECTION_ID]
    days: Annotated[str, DAYS]
    start: Annotated[str, CLOCK]
    end: Annotated[str, CLOCK]


@dataclass
class CourseInput(Output):
    course: Annotated[str, COURSE]


@dataclass
class CourseOutput(Output):
    course: Annotated[str, COURSE]
    title: Annotated[str, "The course's title"]
    credits: Annotated[int, "Its credit hours"]
    prereqs: Annotated[list[str], "The courses that must be passed before taking it"]
    sections: Annotated[list[Section], "Its sections this term"]


@dataclass
class CheckScheduleInput(Output):
    section_ids: Annotated[list[str], "The sections to check together"]
    completed: Annotated[list[str], COMPLETED]
    max_credits: Annotated[int, MAX_CREDITS]


@dataclass
class CheckScheduleOutput(Output):
    valid: Annotated[bool, "Whether the sections can all be taken together"]
    credits: Annotated[int, "Their total credit hours"]
    problems: Annotated[list[str], "Every reason they cannot: a time clash, a missing prerequisite, a course twice, too many credits"]


@dataclass
class ScheduleInput(Output):
    courses: Annotated[list[str], "The courses the student wants this term, each a course code"]
    completed: Annotated[list[str], COMPLETED]
    max_credits: Annotated[int, MAX_CREDITS]


@dataclass
class SectionFact(Output):
    section_id: Annotated[str, SECTION_ID]
    course: Annotated[str, COURSE]
    credits: Annotated[int, "The course's credit hours"]
    days: Annotated[str, DAYS]
    start: Annotated[str, CLOCK]
    end: Annotated[str, CLOCK]


@dataclass
class FactsOutput(Output):
    feasible: Annotated[bool, "Whether any choice of sections satisfies every rule"]
    sections: Annotated[list[SectionFact], "Every section of the wanted courses"]
    blocked: Annotated[list[str], "Wanted courses whose prerequisites are not all completed"]
    example: Annotated[list[str], "One schedule that satisfies every rule; empty when none does"]
