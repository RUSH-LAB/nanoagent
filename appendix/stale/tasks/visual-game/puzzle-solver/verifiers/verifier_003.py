"""Use case 003 of puzzle-solver: Level 18."""

from shapes import check as check_answer
from shapes import solve

EXPECTED = solve("003", "level_18.txt")


def check(run):
    return check_answer(run, EXPECTED)
