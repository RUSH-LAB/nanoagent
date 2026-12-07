"""Use case 004 of shortest-path-grid: an 8 by 8 grid with dense walls."""

from grid import check_answer, expected

# The start and the target as (row, col), as the message gives them.
START, TARGET = (0, 0), (7, 7)
EXPECTED = expected("004", START, TARGET)


def check(run):
    return check_answer(run, "004", EXPECTED)
