"""Use case 001 of shortest-path-grid: two gaps in a wall, the near one costly and the far one free."""

from grid import check_answer, expected

# The start and the target as (row, col), as the message gives them.
START, TARGET = (0, 0), (2, 0)
EXPECTED = expected("001", START, TARGET)


def check(run):
    return check_answer(run, "001", EXPECTED)
