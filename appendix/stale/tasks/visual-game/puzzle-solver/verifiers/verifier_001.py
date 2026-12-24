"""Use case 001 of puzzle-solver: Level 7."""

from shapes import check as check_answer
from shapes import solve

EXPECTED = solve("001", "level_07.txt")


def check(run):
    return check_answer(run, EXPECTED)
