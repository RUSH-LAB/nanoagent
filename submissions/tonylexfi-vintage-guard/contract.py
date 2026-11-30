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
    SOLVE = "tonylexfi-vintage-guard"


@dataclass
class Release(Output):
    id: Annotated[str, "Observation identifier"]
    series: Annotated[str, "Series identifier"]
    period: Annotated[str, "ISO YYYY-MM observation period"]
    value: Annotated[int, "Observed integer value, zero is valid"]
    published_at: Annotated[str, "UTC timestamp YYYY-MM-DDTHH:MM:SSZ"]
    revision: Annotated[int, "Revision tie-breaker"]


@dataclass
class CaseInput(Output):
    case: Annotated[Case, "Which reproducible fixture case to solve"]


@dataclass
class DataOutput(Output):
    case: Annotated[Case, "Case identity"]
    as_of: Annotated[str, "Inclusive UTC availability cutoff"]
    wanted_series: Annotated[list[str], "Series to include"]
    releases: Annotated[list[Release], "Release ledger, including later revisions"]


@dataclass
class AnswerRow(Output):
    series: Annotated[str, "Series identifier"]
    period: Annotated[str, "Observation period"]
    observation_id: Annotated[str, "Chosen release"]
    value: Annotated[int, "Chosen release value"]


@dataclass
class AnswerInput(Output):
    rows: Annotated[list[AnswerRow], "Complete answer rows in the required canonical order"]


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
