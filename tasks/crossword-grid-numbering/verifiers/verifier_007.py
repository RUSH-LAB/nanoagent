"""Use case 007 of crossword-grid-numbering: a 13x13 from a file with two squares the prompt names (row and column, counted from 1) turned black first."""

from clues import check_answer, expected, read_grid

BLACKENED = [(4, 1), (10, 13)]
ROWS = [
    "".join("#" if (r + 1, c + 1) in BLACKENED else square for c, square in enumerate(row))
    for r, row in enumerate(read_grid("007", "themeless_13.txt"))
]
EXPECTED = expected(ROWS)


def check(run):
    return check_answer(run, EXPECTED)
