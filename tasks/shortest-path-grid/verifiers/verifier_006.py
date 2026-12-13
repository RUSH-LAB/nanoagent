"""Use case 006 of shortest-path-grid: a strategy game's 40 by 60 terrain map, where a winding river of costly tiles is crossed only at three bridges."""

from grid import check_answer, expected

# The start and the target as (row, col), as the message gives them.
START, TARGET = (0, 0), (39, 59)
EXPECTED = expected("006", START, TARGET)


def check(run):
    return check_answer(run, "006", EXPECTED)
