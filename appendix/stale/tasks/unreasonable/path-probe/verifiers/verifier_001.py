"""Use case 001 of path-probe: a branch to the data center, one best path."""

from ospf import check_path, expected

# What the message says: the routers at each end, and any link it says is down.
START, GOAL, DOWN = 'br-east', 'dc-edge', []
EXPECTED = expected("001", START, GOAL, DOWN)


def check(run):
    return check_path(run, "001", START, GOAL, DOWN, EXPECTED)
