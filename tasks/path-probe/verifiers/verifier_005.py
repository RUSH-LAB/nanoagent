"""Use case 005 of path-probe: site 1 to site 8 with the dist-2 to dist-4 link down for maintenance."""

from ospf import check_path, expected

# What the message says: the routers at each end, and any link it says is down.
START, GOAL, DOWN = 'harbor-br1', 'hq-edge', [('dist-2', 'dist-4')]
EXPECTED = expected("005", START, GOAL, DOWN)


def check(run):
    return check_path(run, "005", START, GOAL, DOWN, EXPECTED)
