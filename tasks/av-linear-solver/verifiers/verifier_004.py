"""Use case 004 of av-linear-solver: the school play tickets, the facts its prompt states as A x = b."""

from fractions import Fraction

from linear import answer, check_answer

NAMES = ['adults', 'students', 'children', 'seniors']
A = [[1, 1, 1, 1], [10, 6, 4, 7], [0, 1, 0, -2], [-1, 0, 1, 0]]
B = [Fraction("412"), Fraction("2676"), Fraction("0"), Fraction("40")]
EXPECTED = answer(NAMES, A, B)


def check(run):
    return check_answer(run, NAMES, A, B)
