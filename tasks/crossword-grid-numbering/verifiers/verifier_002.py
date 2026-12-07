"""Use case 002 of crossword-grid-numbering: a symmetric 7x7 Sunday mini from a file."""

from clues import check_answer, expected, read_grid

ROWS = read_grid("002", "sunday_mini.txt")
EXPECTED = expected(ROWS)


def check(run):
    return check_answer(run, EXPECTED)
