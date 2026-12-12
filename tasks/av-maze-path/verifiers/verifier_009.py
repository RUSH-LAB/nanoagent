"""Use case 009 of av-maze-path: the shortest route through vault.txt, any route of that length accepted."""

from route import check_route, expected

EXPECTED = expected("009", "vault.txt")


def check(run):
    return check_route(run, "009", "vault.txt", EXPECTED)
