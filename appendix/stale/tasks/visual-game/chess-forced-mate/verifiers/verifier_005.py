"""Use case 005 of chess-forced-mate: the prompt's position, Black to move, searched to 4, since it names no limit."""

from mate import check_mate, solve

EXPECTED = solve("8/1P6/PP2k3/4p3/1K6/p7/4p3/3r2rN b - - 0 1", 4)


def check(run):
    return check_mate(run, EXPECTED)
