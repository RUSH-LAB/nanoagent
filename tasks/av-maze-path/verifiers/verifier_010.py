"""Use case 010 of av-maze-path: the shortest route through arena_v2.txt, any route of that length accepted."""

from route import check_route, expected

EXPECTED = expected("010", "arena_v2.txt")


def check(run):
    return check_route(run, "010", "arena_v2.txt", EXPECTED)
