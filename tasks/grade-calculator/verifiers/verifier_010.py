"""Use case 010 of grade-calculator."""

from grades import check as check_grades
from grades import solve

EXPECTED = solve("010")


def check(run):
    return check_grades(run, EXPECTED)
