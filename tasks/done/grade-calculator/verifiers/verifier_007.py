"""Use case 007 of grade-calculator."""

from grades import check as check_grades
from grades import solve

EXPECTED = solve("007")


def check(run):
    return check_grades(run, EXPECTED)
