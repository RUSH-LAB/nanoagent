"""Use case 004 of crossword-grid-numbering: a full 15x15 daily grid."""

from clues import check_answer, expected, read_grid

ROWS = read_grid("004", "daily_15x15.txt")
EXPECTED = expected(ROWS)


def check(run):
    return check_answer(run, EXPECTED)
