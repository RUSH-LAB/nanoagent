"""Use case 003 of chess-forced-mate."""

from mate import check_mate

EXPECTED = {"mate_in": 1, "first_moves": ["f2f1n"]}


def check(run):
    return check_mate(run, EXPECTED)
