"""Use case 003 of grade-calculator: HIST 210."""

from grades import check as check_grades
from grades import solve

EXPECTED = solve("003")


def check(run):
    return check_grades(run, EXPECTED)
