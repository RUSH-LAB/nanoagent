"""Use case 006 of grade-calculator."""

from grades import check as check_grades
from grades import solve

EXPECTED = solve("006")


def check(run):
    return check_grades(run, EXPECTED)
