"""Use case 003 of chess-forced-mate: r3k2r/1R5p/5p2/8/7Q/5K2/8/8 w kq - 0 1, searched to 3."""

from mate import check_mate

EXPECTED = {"mate_in": 3, "first_moves": ["h4e1", "h4e4"]}


def check(run):
    return check_mate(run, EXPECTED)
