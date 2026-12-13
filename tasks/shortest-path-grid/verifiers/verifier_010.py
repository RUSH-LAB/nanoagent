"""Use case 010 of shortest-path-grid: a 61 by 61 weighted maze with a few loops."""

from grid import check_answer, expected

# The start and the target as (row, col), as the message gives them.
START, TARGET = (0, 0), (60, 60)
EXPECTED = expected("010", START, TARGET)


def check(run):
    return check_answer(run, "010", EXPECTED)
