"""Use case 004 of grade-calculator: MATH 150."""

from grades import check as check_grades
from grades import solve

EXPECTED = solve("004")


def check(run):
    return check_grades(run, EXPECTED)
