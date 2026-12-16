"""What every tsp-map verifier shares: the places as the prompt states them (name and position in metres), the
student's tour rules (verifier/tsp.py: distance, table, tour_length and shortest_tour, copied below unchanged), and
the reply's route checked: any shortest round trip from the start is right. A place is written as the person names
it: capitals and a leading "the" don't matter."""

import json
import re
from math import isqrt
from pathlib import Path


def distance(a, b):
    squared = (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
    root = isqrt(squared)
    return root + 1 if squared - root * root > root else root


def table(cities):
    """Every pair's distance: row i, column j is city i + 1 to city j + 1."""
    return [[distance(a, b) for b in cities] for a in cities]


def tour_length(tour, distances):
    """The length of the closed tour: each step's distance, and the return to the first city."""
    return sum(distances[a - 1][b - 1] for a, b in zip(tour, tour[1:] + tour[:1]))


def shortest_tour(distances):
    """(length, tour) of a shortest closed tour, by Held-Karp: the tour starts at city 1 and, of the
    two directions, takes the one whose second city has the smaller id. Ties go to smaller ids."""
    count = len(distances)
    if count == 1:
        return 0, [1]
    full = (1 << count) - 1
    # best[(mask, end)]: the shortest path from city 1 through the cities of mask, ending at end.
    best = {(1 | 1 << end, end): (distances[0][end], 0) for end in range(1, count)}
    for size in range(3, count + 1):
        for mask in range(1, full + 1, 2):
            if mask.bit_count() != size:
                continue
            for end in range(1, count):
                if not mask >> end & 1:
                    continue
                before = mask ^ 1 << end
                options = [
                    (best[(before, last)][0] + distances[last][end], last)
                    for last in range(1, count)
                    if before >> last & 1 and (before, last) in best
                ]
                best[(mask, end)] = min(options)
    length, end = min((best[(full, end)][0] + distances[end][0], end) for end in range(1, count))
    path, mask = [], full
    while end:
        path.append(end + 1)
        mask, end = mask ^ 1 << end, best[(mask, end)][1]
    tour = [1, *reversed(path)]
    if count > 2 and tour[1] > tour[-1]:
        tour = [1, *reversed(tour[1:])]
    return length, tour


def answer(places, start):
    """places: [(name, (east, north))] as the prompt lists them; start: the name the route begins and ends at.
    One right answer: the student's shortest tour, turned to begin at the start."""
    names = [name for name, _ in places]
    length, tour = shortest_tour(table([position for _, position in places]))
    at = tour.index(names.index(start) + 1)
    route = [names[city - 1] for city in tour[at:] + tour[:at]]
    return [f"Route: {', '.join(route + route[:1])}", f"Length: {length} m"]


def spelling(name):
    """A place name as compared: case folded, a leading "the" dropped ("the north gate" is "North gate")."""
    return re.sub(r"^the\s+", "", name.strip().casefold())


def check_answer(run, places, start):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    if len(got) != 2 or not got[0].startswith("Route: ") or not re.fullmatch(r"Length: \d+ m", got[1]):
        return {"correct": False, "reason": f"the answer is not a Route line and a Length line: {got}"}
    names = [spelling(name) for name, _ in places]
    start = spelling(start)
    route = [spelling(name) for name in got[0][len("Route: "):].split(", ")]
    if route[0] != start or route[-1] != start:
        return {"correct": False, "reason": f"the route does not begin and end at {start}: {route}"}
    if sorted(route[1:-1]) != sorted(name for name in names if name != start):
        return {"correct": False, "reason": f"the route does not visit every other place exactly once: {route}"}
    distances = table([position for _, position in places])
    shortest = shortest_tour(distances)[0]
    length = tour_length([names.index(name) + 1 for name in route[:-1]], distances)
    if length != shortest:
        return {"correct": False, "reason": f"the route is {length} m, not a shortest one ({shortest} m)"}
    if got[1] != f"Length: {shortest} m":
        return {"correct": False, "reason": f"the answer has {got[1]!r} where 'Length: {shortest} m' belongs"}
    return {"correct": True, "reason": "a shortest route, with its length"}
