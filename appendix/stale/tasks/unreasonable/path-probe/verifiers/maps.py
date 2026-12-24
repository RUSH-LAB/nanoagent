"""The submission's cheapest-route search, over the map put in MAPS."""

from __future__ import annotations

# case -> (start, goal, [(one end, other end, cost), ...]), as the submission keeps its maps.
MAPS = {}


def nodes_of(case: str) -> list[str]:
    """Every node on ``case``'s map, in the order the links first name them."""
    _, _, links = MAPS[case]
    seen: list[str] = []
    for one, other, _ in links:
        for node in (one, other):
            if node not in seen:
                seen.append(node)
    return sorted(seen)


def cheapest(case: str) -> tuple[list[str], int]:
    """A cheapest route from ``case``'s start to its goal, and what it costs."""
    start, goal, links = MAPS[case]
    far = {node: None for node in nodes_of(case)}  # None stands for "no route found yet"
    far[start] = 0
    came: dict[str, str] = {}
    left = set(far)
    while left:
        here = min((node for node in left if far[node] is not None), key=lambda node: far[node], default=None)
        if here is None:
            break
        left.discard(here)
        for one, other, cost in links:
            for tail, head in ((one, other), (other, one)):
                if tail != here or head not in left:
                    continue
                through = far[here] + cost
                if far[head] is None or through < far[head]:
                    far[head] = through
                    came[head] = here
    if far[goal] is None:
        raise ValueError(f"the {case} map has no route from {start} to {goal}")
    route = [goal]
    while route[-1] != start:
        route.append(came[route[-1]])
    return list(reversed(route)), far[goal]
