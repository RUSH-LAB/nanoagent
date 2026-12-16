"""Use case 003 of av-maze-path: the shortest route through sewers.txt, any route of that length accepted."""

from route import check_route, expected

EXPECTED = expected("003", "sewers.txt")


def check(run):
    return check_route(run, "003", "sewers.txt", EXPECTED)
