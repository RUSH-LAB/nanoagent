"""Use case 005 of grade-calculator: CHEM 330."""

from grades import check as check_grades
from grades import solve

EXPECTED = solve("005")


def check(run):
    return check_grades(run, EXPECTED)
