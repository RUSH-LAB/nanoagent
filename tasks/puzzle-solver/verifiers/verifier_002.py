"""Use case 002 of puzzle-solver: Level 12."""

from shapes import check as check_answer
from shapes import solve

EXPECTED = solve("002", "level_12.txt")


def check(run):
    return check_answer(run, EXPECTED)
