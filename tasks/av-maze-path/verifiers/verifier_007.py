"""Use case 007 of av-maze-path: the shortest route through river_crossing.txt, any route of that length accepted."""

from route import check_route, expected

EXPECTED = expected("007", "river_crossing.txt")


def check(run):
    return check_route(run, "007", "river_crossing.txt", EXPECTED)
