"""Use case 006 of path-probe: two simultaneous link outages forcing a cheaper multi-hop ring detour."""

from ospf import check_path, expected

START, GOAL, DOWN = "campus-gw", "cloud-gw", [("agg-north", "core-a"), ("agg-south", "ring-2")]
EXPECTED = expected("006", START, GOAL, DOWN)


def check(run):
    return check_path(run, "006", START, GOAL, DOWN, EXPECTED)
