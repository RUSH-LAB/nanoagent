"""Use case 002 of chess-forced-mate."""

from mate import check_mate

EXPECTED = {"mate_in": 2, "first_moves": ["e6d7", "e6e7", "e6g4", "f6f7"]}


def check(run):
    return check_mate(run, EXPECTED)
