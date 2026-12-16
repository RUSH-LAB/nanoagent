"""Use case 008 of path-probe: three-way ECMP tie after draining primary spine link."""

from ospf import check_path, expected

START, GOAL, DOWN = "leaf-a", "wan-exit", [("leaf-a", "spine-1")]
EXPECTED = expected("008", START, GOAL, DOWN)


def check(run):
    return check_path(run, "008", START, GOAL, DOWN, EXPECTED)
