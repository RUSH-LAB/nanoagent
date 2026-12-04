"""Use case 001 of chess-forced-mate."""

from mate import check_mate

EXPECTED = {"mate_in": 1, "first_moves": ["a1a8"]}


def check(run):
    return check_mate(run, EXPECTED)
