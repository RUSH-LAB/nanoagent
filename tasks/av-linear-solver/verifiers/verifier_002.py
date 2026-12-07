"""Use case 002 of av-linear-solver: the snack hut, the facts its prompt states as A x = b."""

from fractions import Fraction

from linear import answer, check_answer

NAMES = ['hot dog', 'drink']
A = [[2, 3], [4, 6]]
B = [Fraction("12"), Fraction("25")]
EXPECTED = answer(NAMES, A, B)


def check(run):
    return check_answer(run, NAMES, A, B)
