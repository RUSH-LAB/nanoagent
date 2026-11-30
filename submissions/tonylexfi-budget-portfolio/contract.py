"""Typed declarations for the task and every tool."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Case(Enum):
    STANDARD = "standard"
    BOUNDARY = "boundary"


class Tool(Enum):
    READ_CASE = "read_case"
    WRITE_RESULT = "write_result"
    REFERENCE = "reference"


class Task(Enum):
    SOLVE = "tonylexfi-budget-portfolio"


@dataclass
class Candidate(Output):
    id: Annotated[str, "Candidate identifier"]
    cost: Annotated[int, "Nonnegative acquisition cost in integer units"]
    value: Annotated[int, "Nonnegative declared utility"]
    targets: Annotated[list[str], "Targets covered"]
    verified: Annotated[bool, "Whether evidence eligibility is verified"]


@dataclass
class CaseInput(Output):
    case: Annotated[Case, "Which reproducible fixture case to solve"]


@dataclass
class DataOutput(Output):
    case: Annotated[Case, "Case identity"]
    budget: Annotated[int, "Maximum total cost"]
    max_sources: Annotated[int, "Maximum number selected"]
    required_targets: Annotated[list[str], "Every target that must be covered"]
    candidates: Annotated[list[Candidate], "Available sources"]


@dataclass
class AnswerRow(Output):
    source_id: Annotated[str, "Selected candidate identifier"]


@dataclass
class AnswerInput(Output):
    rows: Annotated[list[AnswerRow], "Complete answer rows in the required canonical order"]

    feasible: Annotated[bool, "Whether a feasible subset exists"]
    total_cost: Annotated[int, "Sum of selected costs, or zero if infeasible"]
    total_value: Annotated[int, "Sum of selected utilities, or zero if infeasible"]


@dataclass
class ResultOutput(Output):
    path: Annotated[str, "Must be result.json in the workspace"]
    count: Annotated[int, "Number of answer rows written"]


@dataclass
class ReferenceOutput(Output):
    case: Annotated[Case, "Pinned case identity"]
    data: Annotated[DataOutput, "Immutable ground-truth case snapshot"]


TOOLS = {
    Tool.READ_CASE: (CaseInput, DataOutput),
    Tool.WRITE_RESULT: (AnswerInput, ResultOutput),
    Tool.REFERENCE: (CaseInput, ReferenceOutput),
}
TASKS = {Task.SOLVE: (CaseInput, ResultOutput)}
