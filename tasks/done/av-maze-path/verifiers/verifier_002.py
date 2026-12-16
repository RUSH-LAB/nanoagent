"""Use case 002 of av-maze-path: the shortest route through crypt.txt, any route of that length accepted."""

from route import check_route, expected

EXPECTED = expected("002", "crypt.txt")


def check(run):
    return check_route(run, "002", "crypt.txt", EXPECTED)
