"""Use case 001 of grade-calculator: BIO 101."""

from grades import check as check_grades
from grades import solve

EXPECTED = solve("001")


def check(run):
    return check_grades(run, EXPECTED)
