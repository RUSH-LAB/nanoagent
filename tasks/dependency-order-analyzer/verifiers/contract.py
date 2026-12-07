"""The student's contract.py, cut to the types the copied solver uses, as plain dataclasses."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated


class ResultKind(Enum):
    ORDER = "order"
    CYCLE = "cycle"


@dataclass
class Dependency:
    prerequisite: Annotated[str, "This component must be installed first; directed edge source"]
    dependent: Annotated[str, "This component requires the prerequisite; directed edge destination"]


@dataclass
class GraphInput:
    components: Annotated[list[str], "All component IDs, unique, nonempty and without surrounding whitespace"]
    dependencies: Annotated[list[Dependency], "Unique directed edges; endpoints must be declared components"]


@dataclass
class InspectInput:
    graph: GraphInput
    component: str


@dataclass
class ComponentOutput:
    component: str
    prerequisites: Annotated[list[str], "Immediate prerequisites, sorted lexicographically"]
    dependents: Annotated[list[str], "Immediate dependents, sorted lexicographically"]


@dataclass
class AnalysisOutput:
    kind: ResultKind
    order: Annotated[list[str], "Every component once, prerequisites first; empty when kind is cycle"]
    cycle: Annotated[list[str], "Closed simple directed cycle, first ID repeated last; empty when kind is order"]
