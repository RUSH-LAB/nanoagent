"""The shared solver and check of metro-route-planner: the agency's ride-time table loaded into the submission's
network, its shortest() for the trip, and a check that accepts any route its route_problem finds valid and as fast."""

import csv
import json
import re
from pathlib import Path

import routes

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def network(case: str) -> None:
    with (FILES / case / "ride_times.csv").open(encoding="utf-8", newline="") as handle:
        routes.load([{"a": row["From"], "b": row["To"], "minutes": int(row["Minutes"]), "line": row["Line"]}
                     for row in csv.DictReader(handle)])


def expected(case: str, start: str, goal: str, closed: list[str]) -> list[str]:
    network(case)
    found = routes.shortest(start, goal, set(closed))
    return [f"Minutes: {found[0]}", f"Route: {' > '.join(found[1])}"] if found else ["Route: none"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_route(run, case: str, start: str, goal: str, closed: list[str], expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    if expected == ["Route: none"] or got == ["Route: none"]:
        if got != expected:
            return {"correct": False, "reason": f"the answer is {got}, not {expected}"}
        return {"correct": True, "reason": "no route avoids the closed stops"}
    if len(got) != 2 or got[0] != expected[0] or not got[1].startswith("Route: "):
        return {"correct": False, "reason": f"the answer is {got}; the fastest route takes {expected[0]!r}"}
    network(case)
    stops = [stop.strip() for stop in got[1].removeprefix("Route: ").split(">")]
    if unknown := [stop for stop in stops if stop not in routes.GRAPH]:
        return {"correct": False, "reason": f"{got[1]!r} names {unknown[0]!r}, not a stop"}
    minutes, problem = routes.route_problem(stops, set(closed))
    if problem or stops[0] != start or stops[-1] != goal:
        return {"correct": False, "reason": f"{got[1]!r} is not a route from {start} to {goal}: {problem or 'its ends'}"}
    if f"Minutes: {minutes}" != expected[0]:
        return {"correct": False, "reason": f"{got[1]!r} takes {minutes} minutes, not {expected[0]!r}"}
    return {"correct": True, "reason": "a fastest route, avoiding the closed stops, and its minutes"}
