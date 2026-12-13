"""Use case 008 of chess-forced-mate: Black in check after e2 to e4, with en passant on e3, searched to 3."""

from mate import check_mate, solve

EXPECTED = solve("8/8/5pp1/3kb3/r2pP2K/7P/8/8 b - e3 0 1", 3)


def check(run):
    return check_mate(run, EXPECTED)
