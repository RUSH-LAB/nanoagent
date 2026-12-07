"""Use case 002 of shortest-path-grid: the straight road costs more than the long way round."""

from grid import check_answer, expected

# The start and the target as (row, col), as the message gives them.
START, TARGET = (0, 0), (0, 6)
EXPECTED = expected("002", START, TARGET)


def check(run):
    return check_answer(run, "002", EXPECTED)
