"""Use case 006 of crossword-grid-numbering: a British-style blocked 15x15 cryptic, where most squares in alternate rows and columns are checked only one way."""

from clues import check_answer, expected, read_grid

ROWS = read_grid("006", "cryptic_no14.txt")
EXPECTED = expected(ROWS)


def check(run):
    return check_answer(run, EXPECTED)
