"""Structured graph inputs and certificate outputs for NanoAgent v0001."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    INSPECT_COMPONENT = "inspect_component"
    ANALYZE_DEPENDENCIES = "analyze_dependencies"


class Task(Enum):
    PLAN_INSTALLATION = "plan-installation"
    ANALYZE_DEPENDENCIES = "analyze-dependencies"


class ResultKind(Enum):
    ORDER = "order"
    CYCLE = "cycle"


@dataclass
class Dependency(Output):
    prerequisite: Annotated[str, "This component must be installed first; directed edge source"]
    dependent: Annotated[str, "This component requires the prerequisite; directed edge destination"]


@dataclass
class GraphInput(Output):
    components: Annotated[list[str], "All component IDs, unique, nonempty and without surrounding whitespace"]
    dependencies: Annotated[list[Dependency], "Unique directed edges; endpoints must be declared components"]


@dataclass
class InspectInput(Output):
    graph: GraphInput
    component: str


@dataclass
class ComponentOutput(Output):
    component: str
    prerequisites: Annotated[list[str], "Immediate prerequisites, sorted lexicographically"]
    dependents: Annotated[list[str], "Immediate dependents, sorted lexicographically"]


@dataclass
class AnalysisOutput(Output):
    kind: ResultKind
    order: Annotated[list[str], "Every component once, prerequisites first; empty when kind is cycle"]
    cycle: Annotated[list[str], "Closed simple directed cycle, first ID repeated last; empty when kind is order"]


TOOLS = {
    Tool.INSPECT_COMPONENT: (InspectInput, ComponentOutput),
    Tool.ANALYZE_DEPENDENCIES: (GraphInput, AnalysisOutput),
}
TASKS = {
    Task.PLAN_INSTALLATION: (GraphInput, AnalysisOutput),
    Task.ANALYZE_DEPENDENCIES: (GraphInput, AnalysisOutput),
}
