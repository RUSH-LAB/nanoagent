"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    LIST_SECTIONS = "list_sections"
    CHECK_SCHEDULE = "check_schedule"
    SCHEDULE_FACTS = "schedule_facts"


class Task(Enum):
    LIST_SECTIONS = "list-sections"
    BUILD_SCHEDULE = "build-schedule"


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
class ScheduleOutput(Output):
    found: Annotated[bool, "Whether some choice of sections fits every wanted course"]
    section_ids: Annotated[list[str], "One section of each wanted course; empty when none fits"]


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


TOOLS = {
    Tool.LIST_SECTIONS: (CourseInput, CourseOutput),
    Tool.CHECK_SCHEDULE: (CheckScheduleInput, CheckScheduleOutput),
    Tool.SCHEDULE_FACTS: (ScheduleInput, FactsOutput),
}
TASKS = {
    Task.LIST_SECTIONS: (CourseInput, CourseOutput),
    Task.BUILD_SCHEDULE: (ScheduleInput, ScheduleOutput),
}
