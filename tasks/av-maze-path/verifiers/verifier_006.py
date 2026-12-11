"""Use case 006 of av-maze-path: the shortest route through boss_level.txt, any route of that length accepted."""

from route import check_route, expected

EXPECTED = expected("006", "boss_level.txt")


def check(run):
    return check_route(run, "006", "boss_level.txt", EXPECTED)
