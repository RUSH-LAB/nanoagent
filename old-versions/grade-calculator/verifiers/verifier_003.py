"""Use case 003 of grade-calculator."""

from grades import check_grades

EXPECTED = [["Rosa", "70.30", "C"], ["Theo", "51.10", "F"], ["Uma", "83.65", "B"]]


def check(run):
    return check_grades(run, EXPECTED)
