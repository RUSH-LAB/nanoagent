from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    INSPECT = "inspect_dinner"


class Task(Enum):
    PLAN = "plan-dinner"


@dataclass
class DinnerInput(Output):
    menu_id: Annotated[str, "roast-chicken or baked-pasta"]
    kitchen_id: Annotated[str, "one-oven or two-ovens"]
    serving_minute: Annotated[int, "Local minute after midnight, e.g. 1080 for 6 p.m."]


@dataclass
class Step(Output):
    id: str
    label: str
    duration: int
    after: list[str]
    hands_on: bool
    equipment: str | None
    temperature: int | None


@dataclass
class Recipe(Output):
    name: str
    steps: list[Step]
    finish: str
    min_hold: int
    max_hold: int


@dataclass
class Oven(Output):
    id: str
    initial_temperature: int


@dataclass
class Transition(Output):
    before: int
    after: int
    duration: int


@dataclass
class InspectDinnerOutput(Output):
    recipes: list[Recipe]
    ovens: list[Oven]
    burners: list[str]
    transitions: list[Transition]
    earliest_minute: int
    serving_minute: int


@dataclass
class ScheduledStep(Output):
    step_id: str
    start_minute: int
    equipment_id: Annotated[str | None, "Assigned oven or burner ID, or null for a cook-only step"]


class PlanKind(Enum):
    SCHEDULE = "schedule"
    INFEASIBLE = "infeasible"


@dataclass
class Plan(Output):
    kind: PlanKind
    steps: Annotated[list[ScheduledStep] | None, "Required for schedule, null for infeasible"]


@dataclass
class DinnerOutput(Output):
    plan: Plan


TOOLS = {Tool.INSPECT: (DinnerInput, InspectDinnerOutput)}
TASKS = {Task.PLAN: (DinnerInput, DinnerOutput)}
