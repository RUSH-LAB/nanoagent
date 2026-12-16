"""Use case 005 of av-maze-path: the shortest route through arena.txt, any route of that length accepted."""

from route import check_route, expected

EXPECTED = expected("005", "arena.txt")


def check(run):
    return check_route(run, "005", "arena.txt", EXPECTED)
