"""Use case 002 of grade-calculator: COMP 480."""

from grades import check as check_grades
from grades import solve

EXPECTED = solve("002")


def check(run):
    return check_grades(run, EXPECTED)
