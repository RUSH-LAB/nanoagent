"""Use case 007 of puzzle-solver: Level 42."""

from shapes import check as check_answer
from shapes import solve

EXPECTED = solve("007", "level_42.txt")


def check(run):
    return check_answer(run, EXPECTED)
