"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    LIST_STOPS = "list_stops"
    NEIGHBORS = "neighbors"
    ROUTE_MINUTES = "route_minutes"
    SHORTEST_ROUTE = "shortest_route"


class Task(Enum):
    LIST_STOPS = "list-stops"
    PLAN_ROUTE = "plan-route"


class Network(Enum):
    HOUSTON = "houston-transit"


STOP = "A stop's name, exactly as list_stops spells it, e.g. Medical Center"
CLOSED = "Stops that are closed: a route may not pass through them"


@dataclass
class Link(Output):
    to: Annotated[str, STOP]
    minutes: Annotated[int, "The ride's length in minutes"]
    line: Annotated[str, "The line that runs it"]


@dataclass
class Edge(Output):
    a: Annotated[str, STOP]
    b: Annotated[str, STOP]
    minutes: Annotated[int, "The ride's length in minutes, the same both ways"]


@dataclass
class StopsInput(Output):
    network: Annotated[Network, "The transit network"]


@dataclass
class StopsOutput(Output):
    stops: Annotated[list[str], "Every stop, sorted by name"]


@dataclass
class NeighborsInput(Output):
    stop: Annotated[str, STOP]


@dataclass
class NeighborsOutput(Output):
    stop: Annotated[str, STOP]
    links: Annotated[list[Link], "Every stop one ride away, and the ride's minutes and line"]


@dataclass
class RouteCheckInput(Output):
    stops: Annotated[list[str], "A route: the stops in the order visited, first to last"]
    closed: Annotated[list[str], CLOSED]


@dataclass
class RouteCheckOutput(Output):
    valid: Annotated[bool, "Whether every step is one ride, no stop repeats and no stop is closed"]
    minutes: Annotated[int, "The route's total minutes; 0 when invalid"]
    problem: Annotated[str, "Why it is invalid; empty when valid"]


@dataclass
class RouteInput(Output):
    start: Annotated[str, STOP]
    goal: Annotated[str, STOP]
    closed: Annotated[list[str], CLOSED]


@dataclass
class RouteOutput(Output):
    reachable: Annotated[bool, "Whether the goal can be reached without a closed stop"]
    stops: Annotated[list[str], "The fastest route, start to goal; empty when unreachable"]
    minutes: Annotated[int, "Its total minutes; 0 when unreachable"]


@dataclass
class ShortestOutput(Output):
    reachable: Annotated[bool, "Whether the goal can be reached without a closed stop"]
    minutes: Annotated[int, "The fastest route's minutes; 0 when unreachable"]
    example: Annotated[list[str], "One fastest route; empty when unreachable"]
    edges: Annotated[list[Edge], "Every ride in the network"]


TOOLS = {
    Tool.LIST_STOPS: (StopsInput, StopsOutput),
    Tool.NEIGHBORS: (NeighborsInput, NeighborsOutput),
    Tool.ROUTE_MINUTES: (RouteCheckInput, RouteCheckOutput),
    Tool.SHORTEST_ROUTE: (RouteInput, ShortestOutput),
}
TASKS = {
    Task.LIST_STOPS: (StopsInput, StopsOutput),
    Task.PLAN_ROUTE: (RouteInput, RouteOutput),
}
