"""Use case 008 of puzzle-solver: Level 9."""

from shapes import check as check_answer
from shapes import solve

EXPECTED = solve("008", "level_09.txt")


def check(run):
    return check_answer(run, EXPECTED)
