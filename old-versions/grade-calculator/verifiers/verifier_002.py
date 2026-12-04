"""Use case 002 of grade-calculator."""

from grades import check_grades

EXPECTED = [["Ada", "93.00", "A"], ["Ben", "81.00", "C"], ["Cleo", "85.00", "B"]]


def check(run):
    return check_grades(run, EXPECTED)
