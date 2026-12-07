"""Use case 001 of av-maze-path: the shortest route through level3.txt, any route of that length accepted."""

from route import check_route, expected

EXPECTED = expected("001", "level3.txt")


def check(run):
    return check_route(run, "001", "level3.txt", EXPECTED)
