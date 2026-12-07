"""Use case 003 of shortest-path-grid: walls enclose the target, so there is no path."""

from grid import check_answer, expected

# The start and the target as (row, col), as the message gives them.
START, TARGET = (0, 0), (3, 3)
EXPECTED = expected("003", START, TARGET)


def check(run):
    return check_answer(run, "003", EXPECTED)
