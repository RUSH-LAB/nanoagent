"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    CHECK_CATALOG = "check_catalog"
    READY_COURSES = "ready_courses"
    CHECK_PLAN = "check_plan"


class Task(Enum):
    CHECK_CATALOG = "check-catalog"
    CHECK_PLAN = "check-plan"
    PLAN_SEMESTERS = "plan-semesters"


class Blocker(Enum):
    UNKNOWN_PREREQUISITE = "unknown_prerequisite"
    COURSE_OVER_CAP = "course_over_cap"
    CYCLE = "cycle"


COURSES = "The catalog: every course to take, each code once, in the order to prefer them"
MAX_CREDITS = "The most credits one semester may hold, 1 to 30"


@dataclass
class Course(Output):
    code: Annotated[str, "The course's code, e.g. COMP 182"]
    credits: Annotated[int, "Its credits, 1 to 12"]
    prereqs: Annotated[list[str], "The codes of the courses that must be taken in an earlier semester, each once"]


@dataclass
class Semester(Output):
    courses: Annotated[list[str], "The codes taken this semester"]


@dataclass
class CatalogInput(Output):
    courses: Annotated[list[Course], COURSES]
    max_credits: Annotated[int, MAX_CREDITS]


@dataclass
class CatalogOutput(Output):
    blocker: Annotated[
        Blocker | None,
        "Why no plan exists, the first that applies: unknown_prerequisite, course_over_cap, cycle; null when one does",
    ]
    courses: Annotated[
        list[str],
        "The courses it blames, in catalog order: those naming an unknown prerequisite, those over the cap, or"
        " those that can never be taken because of a cycle; empty when blocker is null",
    ]


@dataclass
class ReadyInput(Output):
    courses: Annotated[list[Course], COURSES]
    done: Annotated[list[str], "The codes already placed in earlier semesters"]


@dataclass
class ReadyOutput(Output):
    ready: Annotated[list[str], "The courses not done whose prerequisites are all done, in catalog order"]


@dataclass
class PlanInput(Output):
    courses: Annotated[list[Course], COURSES]
    max_credits: Annotated[int, MAX_CREDITS]
    semesters: Annotated[list[Semester], "A plan, first semester first"]


@dataclass
class PlanCheckOutput(Output):
    credits: Annotated[list[int], "Each semester's credits, counting only catalog courses"]
    unknown: Annotated[list[str], "Codes in the plan that are not in the catalog, in plan order"]
    repeated: Annotated[list[str], "Catalog courses placed more than once, in catalog order"]
    missing: Annotated[list[str], "Catalog courses never placed, in catalog order"]
    early: Annotated[list[str], "Courses placed no later than one of their prerequisites, or without it, in catalog order"]
    over_cap: Annotated[list[int], "The 1-based numbers of semesters over max_credits"]
    empty: Annotated[list[int], "The 1-based numbers of semesters with no courses"]
    valid: Annotated[bool, "Whether every list above but credits is empty"]


@dataclass
class SemestersInput(Output):
    courses: Annotated[list[Course], COURSES]
    max_credits: Annotated[int, MAX_CREDITS]


@dataclass
class PlanOutput(Output):
    blocker: Annotated[Blocker | None, "check_catalog's blocker, or null when a plan exists"]
    semesters: Annotated[
        list[Semester],
        "A valid plan no longer than the greedy plan check_plan accepts; empty when blocker is set",
    ]


TOOLS = {
    Tool.CHECK_CATALOG: (CatalogInput, CatalogOutput),
    Tool.READY_COURSES: (ReadyInput, ReadyOutput),
    Tool.CHECK_PLAN: (PlanInput, PlanCheckOutput),
}
TASKS = {
    Task.CHECK_CATALOG: (CatalogInput, CatalogOutput),
    Task.CHECK_PLAN: (PlanInput, PlanCheckOutput),
    Task.PLAN_SEMESTERS: (SemestersInput, PlanOutput),
}
