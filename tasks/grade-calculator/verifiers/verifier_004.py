"""Use case 004 of grade-calculator."""

from grades import check_grades

EXPECTED = [["Priya", "84.50", "B"], ["Quinn", "", "INC"], ["Ravi", "63.00", "D"]]


def check(run):
    return check_grades(run, EXPECTED)
