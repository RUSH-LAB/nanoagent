"""Use case 010 of puzzle-solver: Level 53."""

from shapes import check as check_answer
from shapes import solve

EXPECTED = solve("010", "level_53.txt")


def check(run):
    return check_answer(run, EXPECTED)
