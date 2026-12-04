"""Use case 005 of chess-forced-mate."""

from mate import check_mate

EXPECTED = {"mate_in": None, "first_moves": []}


def check(run):
    return check_mate(run, EXPECTED)
