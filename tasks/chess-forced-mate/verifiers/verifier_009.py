"""Use case 009 of chess-forced-mate: White's lone rook against a bare king, searched to 2."""

from mate import check_mate, solve

EXPECTED = solve("8/7k/8/5K2/8/8/8/R7 w - - 0 1", 2)


def check(run):
    return check_mate(run, EXPECTED)
