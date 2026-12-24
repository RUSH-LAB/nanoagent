"""The student's contract.py, cut to the types the copied solver uses, as plain dataclasses."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated


class Policy(Enum):
    FCFS = "fcfs"
    SSTF = "sstf"
    SCAN = "scan"


class Direction(Enum):
    UP = "up"
    DOWN = "down"


@dataclass
class ComputeInput:
    cylinders: Annotated[int, "cylinders"]
    head: Annotated[int, "head"]
    requests: Annotated[list[int], "requests"]
    policy: Annotated[Policy, "policy"]
    direction: Annotated[Direction, "direction"]


@dataclass
class ComputeOutput:
    order: Annotated[list[int], "order"]
    path: Annotated[list[int], "path"]
    movement: Annotated[int, "movement"]
