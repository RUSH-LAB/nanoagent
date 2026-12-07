"""Use case 004 of av-maze-path: the shortest route through keep_level.txt, any route of that length accepted."""

from route import check_route, expected

EXPECTED = expected("004", "keep_level.txt")


def check(run):
    return check_route(run, "004", "keep_level.txt", EXPECTED)
