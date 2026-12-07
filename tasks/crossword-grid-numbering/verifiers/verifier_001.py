"""Use case 001 of crossword-grid-numbering: a 5x5 mini told in words, black only in the top-left and bottom-right corners."""

from clues import check_answer, expected

ROWS = ["#....", ".....", ".....", ".....", "....#"]
EXPECTED = expected(ROWS)


def check(run):
    return check_answer(run, EXPECTED)
