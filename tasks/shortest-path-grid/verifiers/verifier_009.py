"""Use case 009 of shortest-path-grid: an office floor with rooms, doorways, carpet and furniture, the target given as halfway down the right-hand wall."""

from grid import check_answer, expected

# The start and the target as (row, col), as the message gives them.
START, TARGET = (0, 0), (10, 30)
EXPECTED = expected("009", START, TARGET)


def check(run):
    return check_answer(run, "009", EXPECTED)
