"""Use case 007 of path-probe: fewest-hops trap with reverse-listed bidirectional fiber ring."""

from ospf import check_path, expected

START, GOAL, DOWN = "branch-west", "metro-hub", []
EXPECTED = expected("007", START, GOAL, DOWN)


def check(run):
    return check_path(run, "007", START, GOAL, DOWN, EXPECTED)
