"""The submission's routes and their search, over the network load() is given."""

import heapq
import itertools

GRAPH: dict[str, list[dict]] = {}


def load(links):
    GRAPH.clear()
    for link in links:
        GRAPH.setdefault(link["a"], []).append({"to": link["b"], "minutes": link["minutes"], "line": link["line"]})
        GRAPH.setdefault(link["b"], []).append({"to": link["a"], "minutes": link["minutes"], "line": link["line"]})


def _stop(name):
    if name not in GRAPH:
        raise ValueError(f"no stop {name!r}; stops: {', '.join(sorted(GRAPH))}")
    return GRAPH[name]


def ride(a, b):
    return next((link["minutes"] for link in GRAPH[a] if link["to"] == b), None)


def route_problem(stops, closed):
    """(minutes, None) for a valid route, else (0, why)."""
    if not stops:
        return 0, "the route is empty"
    for stop in stops:
        _stop(stop)
    if len(set(stops)) != len(stops):
        return 0, "the route visits a stop twice"
    if shut := [stop for stop in stops if stop in closed]:
        return 0, f"{shut[0]} is closed"
    total = 0
    for a, b in itertools.pairwise(stops):
        minutes = ride(a, b)
        if minutes is None:
            return 0, f"no ride from {a} to {b}"
        total += minutes
    return total, None


def shortest(start, goal, closed):
    """(minutes, route) of one fastest route that avoids the closed stops, or None."""
    _stop(start)
    _stop(goal)
    best = {start: 0}
    queue = [(0, [start])]
    while queue:
        minutes, route = heapq.heappop(queue)
        here = route[-1]
        if here == goal:
            return minutes, route
        if minutes > best[here]:
            continue
        for link in GRAPH[here]:
            nxt, total = link["to"], minutes + link["minutes"]
            if nxt not in closed and total < best.get(nxt, total + 1):
                best[nxt] = total
                heapq.heappush(queue, (total, [*route, nxt]))
    return None
