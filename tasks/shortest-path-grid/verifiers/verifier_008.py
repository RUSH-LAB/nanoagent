"""Use case 008 of shortest-path-grid: a puzzle level of free ice, spikes and walls, two long walls with one gap each, and many equally cheap routes."""

from grid import check_answer, expected

# The start and the target as (row, col), as the message gives them.
START, TARGET = (24, 0), (0, 24)
EXPECTED = expected("008", START, TARGET)


def check(run):
    return check_answer(run, "008", EXPECTED)
