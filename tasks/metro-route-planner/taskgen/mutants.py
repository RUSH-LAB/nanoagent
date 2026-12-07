"""Checks that each plausible mistake changes at least one case's answer.

    cd tasks/metro-route-planner/verifiers && python3 ../taskgen/mutants.py
"""

import importlib
import sys
from collections import deque

sys.path.insert(0, ".")
import routes  # noqa: E402
import trips  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
V = {n: importlib.import_module(f"verifier_{n}") for n in CASES}


def minutes(n, search):
    trips.network(n)
    found = search(V[n].START, V[n].GOAL, set(V[n].CLOSED))
    return found[0] if found else None


def right(n):
    return int(V[n].EXPECTED[0].split(": ")[1]) if V[n].EXPECTED != ["Route: none"] else None


def fewest_rides(start, goal, closed):
    queue, seen = deque([[start]]), {start}
    while queue:
        route = queue.popleft()
        if route[-1] == goal:
            return routes.route_problem(route, closed)[0], route
        for link in sorted(routes.GRAPH[route[-1]], key=lambda link: link["to"]):
            if link["to"] not in seen and link["to"] not in closed:
                seen.add(link["to"])
                queue.append([*route, link["to"]])
    return None


MUTANTS = {
    "closed stations ignored": lambda start, goal, closed: routes.shortest(start, goal, set()),
    "fewest rides instead of fewest minutes": fewest_rides,
}
failed = False
for name, search in MUTANTS.items():
    wrong = [n for n in CASES if minutes(n, search) != right(n)]
    print(f"{name}: changes {wrong or 'NOTHING'}")
    failed |= not wrong
raise SystemExit(failed)
