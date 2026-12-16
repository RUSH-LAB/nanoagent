"""Use case 006 of puzzle-solver: Level 36."""

from shapes import check as check_answer
from shapes import solve

EXPECTED = solve("006", "level_36.txt")


def check(run):
    return check_answer(run, EXPECTED)
