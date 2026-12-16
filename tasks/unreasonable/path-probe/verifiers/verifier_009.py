"""Use case 009 of path-probe: double greedy-trap 12-router network."""

from ospf import check_path, expected

START, GOAL, DOWN = "site-src", "site-dst", []
EXPECTED = expected("009", START, GOAL, DOWN)


def check(run):
    return check_path(run, "009", START, GOAL, DOWN, EXPECTED)
