"""Use case 004 of puzzle-solver: Level 23."""

from shapes import check as check_answer
from shapes import solve

EXPECTED = solve("004", "level_23.txt")


def check(run):
    return check_answer(run, EXPECTED)
