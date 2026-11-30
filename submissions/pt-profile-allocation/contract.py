"""Each tool's and task's typed input and output (see nanoagent.plugin.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    GET_UNIVERSE = "get_universe"
    PIN_OPTIMUM = "pin_optimum"


class Task(Enum):
    ALLOCATE_PORTFOLIO = "allocate-portfolio"


class Case(Enum):
    CONSERVATIVE = "conservative"
    MODERATE = "moderate"
    AGGRESSIVE = "aggressive"
    ALL_NEGATIVE = "all-negative"
    BAD_LIMITS = "bad-limits"


class Status(Enum):
    OK = "ok"
    INVALID_INPUT = "invalid-input"


CASE = "Which fixed case: conservative, moderate, aggressive, all-negative or bad-limits"


@dataclass
class AllocateInput(Output):
    case: Annotated[Case, CASE]


@dataclass
class Candidate(Output):
    ticker: str
    sector: str
    score: Annotated[float, "The combined signal score: higher is better; a score of 0 or below is never worth holding"]


@dataclass
class UniverseOutput(Output):
    case: Annotated[Case, "The case that was read"]
    max_position: Annotated[float, "The largest weight one stock may have"]
    max_sector: Annotated[float, "The largest total weight one sector may have"]
    min_cash: Annotated[float, "The smallest cash weight"]
    universe: Annotated[list[Candidate], "The stocks that may be held"]


@dataclass
class AllocationOutput(Output):
    case: Annotated[Case, "The case this report is for, copied from the task"]
    status: Annotated[Status, "ok, or invalid-input when the limits cannot be met (a limit outside its range, a duplicate ticker)"]
    weights: Annotated[dict[str, float], "Ticker to weight; leave out tickers with weight 0; {} when invalid-input or all cash"]
    cash: Annotated[float | None, "The cash weight: 1 minus the sum of the weights; null when invalid-input"]


@dataclass
class PinOutput(Output):
    case: Annotated[Case, "The case pinned"]
    status: Annotated[Status, "ok or invalid-input"]
    max_position: float
    max_sector: float
    min_cash: float
    universe: list[Candidate]
    best_objective: Annotated[float | None, "The highest possible sum of weight x score; null when invalid-input"]


TOOLS = {
    Tool.GET_UNIVERSE: (AllocateInput, UniverseOutput),
    Tool.PIN_OPTIMUM: (AllocateInput, PinOutput),
}
TASKS = {
    Task.ALLOCATE_PORTFOLIO: (AllocateInput, AllocationOutput),
}
