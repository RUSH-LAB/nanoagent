"""Use case 002 of chess-forced-mate: 1k6/2R3p1/2K5/1pPp4/8/8/8/3B4 w - d6 0 1, searched to 3."""

from mate import check_mate

EXPECTED = {"mate_in": 3, "first_moves": ["c5d6", "c6b6", "d1g4"]}


def check(run):
    return check_mate(run, EXPECTED)
