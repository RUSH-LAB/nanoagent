"""The shared solver and check of path-probe: the topology export read into the submission's map (a link the
person says is down left out), its cheapest() for the path, and a check that accepts any path as cheap."""

import csv
import itertools
import json
import re
from pathlib import Path

import maps

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def links(case: str, down: list[tuple[str, str]]) -> list[tuple[str, str, int]]:
    out = {frozenset(pair) for pair in down}
    with (FILES / case / "topology.csv").open(encoding="utf-8", newline="") as handle:
        rows = [(row["Side A"], row["Side B"], int(row["OSPF cost"])) for row in csv.DictReader(handle)]
    return [row for row in rows if frozenset(row[:2]) not in out]


def expected(case: str, start: str, goal: str, down: list[tuple[str, str]]) -> list[str]:
    maps.MAPS[case] = (start, goal, links(case, down))
    route, cost = maps.cheapest(case)
    return [f"Path: {' > '.join(route)}", f"Cost: {cost}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_path(run, case: str, start: str, goal: str, down: list[tuple[str, str]], expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    if len(got) != 2 or not got[0].startswith("Path: ") or got[1] != expected[1]:
        return {"correct": False, "reason": f"the answer is {got}; the best path costs {expected[1]!r}"}
    hops = [router.strip() for router in got[0].removeprefix("Path: ").split(">")]
    cost = {frozenset((one, other)): metric for one, other, metric in links(case, down)}
    if hops[0] != start or hops[-1] != goal or len(set(hops)) != len(hops):
        return {"correct": False, "reason": f"{got[0]!r} is not a loop-free path from {start} to {goal}"}
    missing = [pair for pair in itertools.pairwise(hops) if frozenset(pair) not in cost]
    if missing:
        return {"correct": False, "reason": f"{got[0]!r} uses {' - '.join(missing[0])}, not a working link"}
    total = sum(cost[frozenset(pair)] for pair in itertools.pairwise(hops))
    if f"Cost: {total}" != expected[1]:
        return {"correct": False, "reason": f"{got[0]!r} costs {total}, not {expected[1]!r}"}
    return {"correct": True, "reason": "a lowest-cost path over the working links, and its cost"}
