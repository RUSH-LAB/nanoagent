"""Use case 005 of crossword-grid-numbering: a 7x7 draft with an all-black row and single white squares."""

from clues import check_answer, expected, read_grid

ROWS = read_grid("005", "draft.txt")
EXPECTED = expected(ROWS)


def check(run):
    return check_answer(run, EXPECTED)
