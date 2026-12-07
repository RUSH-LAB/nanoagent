"""Use case 005 of puzzle-solver: Level 31."""

from shapes import check as check_answer
from shapes import solve

EXPECTED = solve("005", "level_31.txt")


def check(run):
    return check_answer(run, EXPECTED)
