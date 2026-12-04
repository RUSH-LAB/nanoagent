"""Use case 005 of grade-calculator."""

from grades import check_grades

EXPECTED = [["Ines", "77.80", "B"], ["Kofi", "71.15", "C"], ["Lena", "93.50", "A"]]


def check(run):
    return check_grades(run, EXPECTED)
