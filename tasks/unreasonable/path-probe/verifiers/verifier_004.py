"""Use case 004 of path-probe: site 1 to site 8 across the whole network."""

from ospf import check_path, expected

# What the message says: the routers at each end, and any link it says is down.
START, GOAL, DOWN = 'harbor-br1', 'hq-edge', []
EXPECTED = expected("004", START, GOAL, DOWN)


def check(run):
    return check_path(run, "004", START, GOAL, DOWN, EXPECTED)
