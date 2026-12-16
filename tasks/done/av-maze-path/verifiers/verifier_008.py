"""Use case 008 of av-maze-path: the shortest route through tutorial.txt, any route of that length accepted."""

from route import check_route, expected

EXPECTED = expected("008", "tutorial.txt")


def check(run):
    return check_route(run, "008", "tutorial.txt", EXPECTED)
