"""Use case 003 of crossword-grid-numbering: a 9x9 pattern with isolated white squares between black ones."""

from clues import check_answer, expected, read_grid

ROWS = read_grid("003", "pattern_v3.txt")
EXPECTED = expected(ROWS)


def check(run):
    return check_answer(run, EXPECTED)
