"""Use case 007 of chess-forced-mate: White's pawn ending, searched to 2."""

from mate import check_mate, solve

EXPECTED = solve("8/k1P5/2K5/8/8/8/8/8 w - - 0 1", 2)


def check(run):
    return check_mate(run, EXPECTED)
