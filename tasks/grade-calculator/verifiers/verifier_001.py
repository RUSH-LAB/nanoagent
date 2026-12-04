"""Use case 001 of grade-calculator."""

from grades import check_grades

EXPECTED = [["Maya", "86.50", "B"], ["Jonah", "68.25", "D"], ["Sofia", "95.75", "A"], ["Liam", "54.00", "F"]]


def check(run):
    return check_grades(run, EXPECTED)
