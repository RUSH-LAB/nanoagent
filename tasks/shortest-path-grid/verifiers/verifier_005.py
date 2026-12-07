"""Use case 005 of shortest-path-grid: a 10 by 10 maze of corridors with costly cells."""

from grid import check_answer, expected

# The start and the target as (row, col), as the message gives them.
START, TARGET = (0, 0), (9, 9)
EXPECTED = expected("005", START, TARGET)


def check(run):
    return check_answer(run, "005", EXPECTED)
