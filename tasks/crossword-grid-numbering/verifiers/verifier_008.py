"""Use case 008 of crossword-grid-numbering: an asymmetric 8x8 drawn by a child, with two-letter entries and a white square walled in on all four sides."""

from clues import check_answer, expected, read_grid

ROWS = read_grid("008", "crossword_for_class.txt")
EXPECTED = expected(ROWS)


def check(run):
    return check_answer(run, EXPECTED)
