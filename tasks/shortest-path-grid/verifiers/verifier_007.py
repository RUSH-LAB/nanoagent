"""Use case 007 of shortest-path-grid: a warehouse floor of shelving rows, where a free conveyor lane and the dock area lead nowhere useful."""

from grid import check_answer, expected

# The start and the target as (row, col), as the message gives them.
START, TARGET = (0, 29), (19, 0)
EXPECTED = expected("007", START, TARGET)


def check(run):
    return check_answer(run, "007", EXPECTED)
