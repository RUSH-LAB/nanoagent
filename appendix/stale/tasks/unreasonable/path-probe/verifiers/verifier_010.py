"""Use case 010 of path-probe: 14-router WAN topology with three simultaneous link outages."""

from ospf import check_path, expected

START, GOAL, DOWN = "hou-edge", "nyc-edge", [("dal-core", "atl-core"), ("chi-core", "nyc-core"), ("iad-core", "nyc-edge")]
EXPECTED = expected("010", START, GOAL, DOWN)


def check(run):
    return check_path(run, "010", START, GOAL, DOWN, EXPECTED)
