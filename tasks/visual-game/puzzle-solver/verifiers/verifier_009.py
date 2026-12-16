"""Use case 009 of puzzle-solver: Level 47."""

from shapes import check as check_answer
from shapes import solve

EXPECTED = solve("009", "level_47.txt")


def check(run):
    return check_answer(run, EXPECTED)
