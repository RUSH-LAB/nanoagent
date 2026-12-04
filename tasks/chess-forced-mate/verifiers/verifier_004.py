"""Use case 004 of chess-forced-mate: k7/8/8/8/7p/6nP/4npPK/7B b - - 0 1, searched to 2."""

from mate import check_mate

EXPECTED = {"mate_in": 1, "first_moves": ["f2f1n", "g3f1"]}


def check(run):
    return check_mate(run, EXPECTED)
