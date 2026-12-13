"""Use case 010 of chess-forced-mate: Black's bishop pair, searched to 4 since the prompt names no limit."""

from mate import check_mate, solve

EXPECTED = solve("8/8/8/8/8/2k5/8/K1bb4 b - - 0 1", 4)


def check(run):
    return check_mate(run, EXPECTED)
