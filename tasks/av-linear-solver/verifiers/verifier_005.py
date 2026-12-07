"""Use case 005 of av-linear-solver: the algebra homework, the facts its prompt states as A x = b."""

from fractions import Fraction

from linear import answer, check_answer

NAMES = ['x', 'y', 'z']
A = [[2, 1, -1], [1, -1, 1], [1, 2, 3]]
B = [Fraction("1"), Fraction("3"), Fraction("3")]
EXPECTED = answer(NAMES, A, B)


def check(run):
    return check_answer(run, NAMES, A, B)
