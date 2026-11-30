from __future__ import annotations

from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import (
    TASKS,
    TOOLS,
    NeighborsInput,
    RouteCheckInput,
    RouteInput,
    RouteOutput,
    ShortestOutput,
    StopsInput,
    Task,
    Tool,
)
from plugin import list_stops, neighbors, route_minutes, shortest_route


# The verifier gets contract instances, as NanoAgent's sandbox builds them from JSON.
def verify_input(tool: str, value: dict) -> dict:
    return verifier.verify_input(tool, build_output(value, TOOLS[Tool(tool)][0]))


def verify_output(tool: str, given: dict, made: dict, workspace: Path) -> dict:
    classes = TOOLS[Tool(tool)]
    return verifier.verify_output(tool, build_output(given, classes[0]), build_output(made, classes[1]), str(workspace))


def reference(trip: dict, workspace: Path) -> ShortestOutput:
    return build_output(plain_output(shortest_route(RouteInput(**trip), workspace)), ShortestOutput)


def plan(trip: dict, stops: list[str], minutes: int, workspace: Path, reachable: bool = True, pinned="ref") -> dict:
    pinned = reference(trip, workspace) if pinned == "ref" else pinned
    output = {"reachable": reachable, "stops": stops, "minutes": minutes}
    return verifier.verify_task("plan-route", build_output(trip, RouteInput), build_output(output, RouteOutput),
                                pinned, str(workspace))


def trip(start: str, goal: str, *closed: str) -> dict:
    return {"start": start, "goal": goal, "closed": list(closed)}


@pytest.mark.parametrize(
    ("route", "stops", "minutes"),
    [
        (trip("Downtown", "Medical Center"), ["Downtown", "Midtown", "Museum District", "Medical Center"], 14),
        # a closure forces the long way round
        (trip("Downtown", "Medical Center", "Museum District"),
         ["Downtown", "EaDo", "UH Central", "Palm Center", "Medical Center"], 31),
        # the train looks direct, but the bus through the Heights is faster
        (trip("Northline", "Galleria"), ["Northline", "Heights", "Montrose", "Greenway", "Uptown", "Galleria"], 40),
        (trip("Galleria", "Galleria"), ["Galleria"], 0),  # start == goal
    ],
)
def test_accepts_a_fastest_route(tmp_path: Path, route: dict, stops: list[str], minutes: int) -> None:
    assert reference(route, tmp_path).minutes == minutes
    assert plan(route, stops, minutes, tmp_path)["valid"] is True


def test_a_tie_accepts_either_fastest_route(tmp_path: Path) -> None:
    route = trip("Montrose", "Rice Village")
    assert plan(route, ["Montrose", "Greenway", "Rice Village"], 19, tmp_path)["valid"] is True
    assert plan(route, ["Montrose", "Midtown", "Museum District", "Rice Village"], 19, tmp_path)["valid"] is True


@pytest.mark.parametrize(
    "route",
    [
        trip("Galleria", "Clear Lake"),  # another part of the network
        trip("Palm Center", "Uptown", "Medical Center", "EaDo"),  # closures cut it off
        trip("Northline", "Fannin South", "Downtown", "Heights"),
    ],
)
def test_unreachable_goals_want_reachable_false(tmp_path: Path, route: dict) -> None:
    assert reference(route, tmp_path).reachable is False
    assert plan(route, [], 0, tmp_path, reachable=False)["valid"] is True
    assert plan(route, [route["start"], route["goal"]], 10, tmp_path)["valid"] is False


DOWNTOWN_MED = trip("Downtown", "Medical Center", "Museum District")


@pytest.mark.parametrize(
    ("stops", "minutes", "why"),
    [
        (["Downtown", "Midtown", "Museum District", "Medical Center"], 14, "closed"),  # ignores the closure
        (["Downtown", "Midtown", "Montrose", "Greenway", "Rice Village", "Medical Center"], 37, "fastest takes 31"),
        (["Downtown", "EaDo", "UH Central", "Palm Center", "Medical Center"], 30, "not the 30 stated"),  # bad sum
        (["Downtown", "EaDo", "Palm Center", "Medical Center"], 25, "no ride from EaDo to Palm Center"),  # teleports
        (["Midtown", "Montrose", "Greenway", "Rice Village", "Medical Center"], 32, "must run from"),  # wrong start
        (["Downtown", "EaDo", "Downtown", "EaDo", "UH Central", "Palm Center", "Medical Center"], 39, "twice"),
        ([], 0, "no route"),  # gave up
    ],
)
def test_rejects_wrong_routes(tmp_path: Path, stops: list[str], minutes: int, why: str) -> None:
    verdict = plan(DOWNTOWN_MED, stops, minutes, tmp_path, reachable=bool(stops))
    assert verdict["valid"] is False and why in verdict["message"]


def test_a_slower_route_gets_partial_credit(tmp_path: Path) -> None:
    slower = ["Downtown", "Midtown", "Montrose", "Greenway", "Rice Village", "Medical Center"]
    assert plan(DOWNTOWN_MED, slower, 37, tmp_path)["score"] == pytest.approx(31 / 37)


def test_rejects_a_verdict_without_a_reference(tmp_path: Path) -> None:
    route = trip("Galleria", "Galleria")
    assert plan(route, ["Galleria"], 0, tmp_path, pinned=None)["valid"] is False


@pytest.mark.parametrize(
    ("tool", "value"),
    [
        ("shortest_route", trip("Downtown", "EaDo", "Downtown")),  # the start is closed
        ("shortest_route", trip("Downtown", "EaDo", "EaDo")),  # the goal is closed
        ("shortest_route", trip("  ", "EaDo")),
        ("shortest_route", trip("Downtown", "EaDo", "Midtown", "Midtown")),
        ("route_minutes", {"stops": [], "closed": []}),
        ("neighbors", {"stop": ""}),
    ],
)
def test_rejects_malformed_inputs(tool: str, value: dict) -> None:
    assert verify_input(tool, value)["valid"] is False


def test_tools_refuse_unknown_stops(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="no stop"):
        neighbors(NeighborsInput(stop="Hobby Airport"), tmp_path)
    with pytest.raises(ValueError, match="no stop"):
        shortest_route(RouteInput(**trip("Downtown", "Hobby Airport")), tmp_path)


def test_stops_and_neighbors_outputs(tmp_path: Path) -> None:
    given = {"network": "houston-transit"}
    made = plain_output(list_stops(build_output(given, StopsInput), tmp_path))
    assert verify_output("list_stops", given, made, tmp_path)["valid"] is True
    assert verifier.verify_task("list-stops", build_output(given, StopsInput),
                                build_output(made, TASKS[Task.LIST_STOPS][1]), None, str(tmp_path))["valid"] is True
    assert verify_output("list_stops", given, {"stops": list(reversed(made["stops"]))}, tmp_path)["valid"] is False
    near = plain_output(neighbors(NeighborsInput(stop="EaDo"), tmp_path))
    assert [link["to"] for link in near["links"]] == ["Downtown", "UH Central", "Magnolia Park"]
    assert verify_output("neighbors", {"stop": "EaDo"}, near, tmp_path)["valid"] is True
    assert verify_output("neighbors", {"stop": "Downtown"}, near, tmp_path)["valid"] is False
    loop = near | {"links": [*near["links"], {"to": "EaDo", "minutes": 1, "line": "Loop"}]}
    assert verify_output("neighbors", {"stop": "EaDo"}, loop, tmp_path)["valid"] is False


def test_route_minutes_output(tmp_path: Path) -> None:
    given = {"stops": ["Downtown", "EaDo", "UH Central"], "closed": []}
    made = plain_output(route_minutes(RouteCheckInput(**given), tmp_path))
    assert made == {"valid": True, "minutes": 10, "problem": ""}
    assert verify_output("route_minutes", given, made, tmp_path)["valid"] is True
    closed = given | {"closed": ["EaDo"]}
    assert plain_output(route_minutes(RouteCheckInput(**closed), tmp_path))["valid"] is False
    assert verify_output("route_minutes", closed, made, tmp_path)["valid"] is False
    assert verify_output("route_minutes", given, made | {"problem": "x"}, tmp_path)["valid"] is False


def test_shortest_output(tmp_path: Path) -> None:
    route = trip("Downtown", "Medical Center")
    made = plain_output(shortest_route(RouteInput(**route), tmp_path))
    assert verify_output("shortest_route", route, made, tmp_path)["valid"] is True
    assert verify_output("shortest_route", route, made | {"minutes": 13}, tmp_path)["valid"] is False
