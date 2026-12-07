"""Checks that each plausible mistake changes at least one case's answer (the cost: any path as cheap passes).

    cd tasks/path-probe/verifiers && python3 ../taskgen/mutants.py
"""

import importlib
import sys
from collections import deque

sys.path.insert(0, ".")
import ospf  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
V = {n: importlib.import_module(f"verifier_{n}") for n in CASES}


def graph(n, down):
    out = {}
    for one, other, cost in ospf.links(n, down):
        out.setdefault(one, []).append((other, cost))
        out.setdefault(other, []).append((one, cost))
    return out


def greedy(n, down):
    """Always take the cheapest link to a router not yet visited."""
    links, here, seen, total = graph(n, down), V[n].START, {V[n].START}, 0
    while here != V[n].GOAL:
        step = min(((cost, nxt) for nxt, cost in links[here] if nxt not in seen), default=None)
        if step is None:
            return None
        total, here = total + step[0], step[1]
        seen.add(here)
    return total


def fewest_hops(n, down):
    links, queue, seen = graph(n, down), deque([(V[n].START, 0)]), {V[n].START}
    while queue:
        here, total = queue.popleft()
        if here == V[n].GOAL:
            return total
        for nxt, cost in sorted(links[here]):
            if nxt not in seen:
                seen.add(nxt)
                queue.append((nxt, total + cost))
    return None


def right(n):
    return int(V[n].EXPECTED[1].split(": ")[1])


def best(n, down):
    return int(ospf.expected(n, V[n].START, V[n].GOAL, down)[1].split(": ")[1])


MUTANTS = {
    "the cheapest next link taken each time": lambda n: greedy(n, V[n].DOWN),
    "the path with the fewest hops": lambda n: fewest_hops(n, V[n].DOWN),
    "the link down for maintenance still used": lambda n: best(n, []),
}
failed = False
for name, mutant in MUTANTS.items():
    wrong = [n for n in CASES if mutant(n) != right(n)]
    print(f"{name}: changes {wrong or 'NOTHING'}")
    failed |= not wrong
raise SystemExit(failed)
