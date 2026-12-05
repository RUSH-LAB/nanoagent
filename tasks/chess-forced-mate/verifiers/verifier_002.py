"""Use case 002 of chess-forced-mate: the prompt's position, with en passant on d6, searched to 3."""

from mate import check_mate, solve

EXPECTED = solve("1k6/2R3p1/2K5/1pPp4/8/8/8/3B4 w - d6 0 1", 3)


def check(run):
    return check_mate(run, EXPECTED)
