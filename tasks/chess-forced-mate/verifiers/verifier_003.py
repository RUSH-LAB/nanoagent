"""Use case 003 of chess-forced-mate: the prompt's position, with Black's castling rights only, searched to 3."""

from mate import check_mate, solve

EXPECTED = solve("r3k2r/1R5p/5p2/8/7Q/5K2/8/8 w kq - 0 1", 3)


def check(run):
    return check_mate(run, EXPECTED)
