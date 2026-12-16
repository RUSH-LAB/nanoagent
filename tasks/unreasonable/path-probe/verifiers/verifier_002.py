"""Use case 002 of path-probe: a warehouse to the data center over two equal-cost paths."""

from ospf import check_path, expected

# What the message says: the routers at each end, and any link it says is down.
START, GOAL, DOWN = 'wh-rtr1', 'dc-edge', []
EXPECTED = expected("002", START, GOAL, DOWN)


def check(run):
    return check_path(run, "002", START, GOAL, DOWN, EXPECTED)
