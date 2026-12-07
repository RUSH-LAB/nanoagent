"""Use case 004 of shortest-path-grid: a robot's floor plan, 8 by 10, with rooms, doorways and carpet that costs more."""

from grid import check_answer, expected

# The start and the target as (row, col), as the message gives them.
START, TARGET = (0, 0), (7, 9)
EXPECTED = expected("004", START, TARGET)


def check(run):
    return check_answer(run, "004", EXPECTED)
