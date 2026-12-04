"""Use case 005 of chess-forced-mate: 8/1P6/PP2k3/4p3/1K6/p7/4p3/3r2rN b - - 0 1, searched to 4."""

from mate import check_mate

EXPECTED = {"mate_in": 4, "first_moves": ["d1b1", "d1d4", "e2e1q", "g1g4"]}


def check(run):
    return check_mate(run, EXPECTED)
