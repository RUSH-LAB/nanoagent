"""Use case 004 of chess-forced-mate: the prompt's position, Black to move, searched to 2."""

from mate import check_mate, solve

EXPECTED = solve("k7/8/8/8/7p/6nP/4npPK/7B b - - 0 1", 2)


def check(run):
    return check_mate(run, EXPECTED)
