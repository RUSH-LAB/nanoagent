"""Use case 003 of path-probe: the lab to the internet edge, where the cheapest first link leads away."""

from ospf import check_path, expected

# What the message says: the routers at each end, and any link it says is down.
START, GOAL, DOWN = 'lab-gw', 'inet-edge', []
EXPECTED = expected("003", START, GOAL, DOWN)


def check(run):
    return check_path(run, "003", START, GOAL, DOWN, EXPECTED)
