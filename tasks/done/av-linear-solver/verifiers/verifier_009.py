"""Use case 009 of av-linear-solver: a homework system whose exact solution has fractions and an ending decimal."""

from fractions import Fraction

from linear import answer, check_answer

NAMES = ["x", "y", "z"]
A = [[4, 1, -3], [2, -3, 1], [1, 2, 2]]
B = [Fraction("2"), Fraction("7"), Fraction("-1")]
EXPECTED = answer(NAMES, A, B)


def check(run):
    return check_answer(run, NAMES, A, B)
