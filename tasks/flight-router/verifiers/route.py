"""A trip's answer, decided by the student's checks.expected and checked with checks.route_problem and
checks.fewest_legs: any route with the fewest flights is right, and EXPECTED holds one of them."""

import json
import re
from pathlib import Path

from checks import DEPARTURES, expected, route_problem
from contract import Status

RESULTS = {
    Status.FOUND: "found",
    Status.NO_SUCH_AIRPORT: "no such airport",
    Status.NO_SUCH_CITY: "no such city",
    Status.SAME_PLACE: "same place",
    Status.NO_FLIGHT: "no flights",
    Status.NO_ROUTE: "no route",
}


def shortest(origins, destinations):
    """One route with the fewest flights (breadth-first, airports taken in code order)."""
    parent = {code: None for code in origins}
    frontier = sorted(origins)
    while frontier:
        following = []
        for before in frontier:
            for after in DEPARTURES.get(before, ()):
                if after not in parent:
                    parent[after] = before
                    following.append(after)
        for code in following:
            if code in destinations:
                route = [code]
                while parent[route[-1]] is not None:
                    route.append(parent[route[-1]])
                return route[::-1]
        frontier = following
    raise ValueError("no route")


def answer(origin, destination):
    """The skill's answer lines for a trip from ``origin`` to ``destination``, as the person names them."""
    status, _fact, origins, destinations = expected(origin, destination)
    if status is not Status.FOUND:
        return [f"Result: {RESULTS[status]}"]
    route = shortest(origins, set(destinations))
    return ["Result: found", f"Flights: {len(route) - 1}", f"Route: {' '.join(route)}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, origin, destination, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    lines = [re.sub(r"\s+", " ", line) for line in lines]
    if lines[0] != expected_lines[0]:
        return {"correct": False, "reason": f"got {lines[0]!r}, expected {expected_lines[0]!r}"}
    if len(lines) != len(expected_lines):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, expected {len(expected_lines)}"}
    if len(lines) == 1:
        return {"correct": True, "reason": f"{expected_lines[0]}, as the answer says"}
    if lines[1] != expected_lines[1]:
        return {"correct": False, "reason": f"got {lines[1]!r}, expected {expected_lines[1]!r}"}
    found = re.fullmatch(r"Route: ([A-Z]{3}(?: [A-Z]{3})+)", lines[2])
    if not found:
        return {"correct": False, "reason": f"{lines[2]!r} is not 'Route: ' and airport codes separated by spaces"}
    route = found.group(1).split()
    _, _, origins, destinations = expected(origin, destination)
    problem = route_problem(route, origins, destinations)
    if problem:
        return {"correct": False, "reason": f"{problem['message']}: {' '.join(route)}"}
    if f"Flights: {len(route) - 1}" != expected_lines[1]:
        return {"correct": False, "reason": f"the route {' '.join(route)} has {len(route) - 1} flights, not the fewest"}
    return {"correct": True, "reason": f"a route of the fewest flights: {' '.join(route)}"}
