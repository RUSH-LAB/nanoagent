"""Use case 003 of av-linear-solver: the bakery, the facts its prompt states as A x = b."""

from fractions import Fraction

from linear import answer, check_answer

NAMES = ['loaf', 'bagel', 'coffee']
A = [[1, 2, 1], [2, 1, 3], [3, 3, 4]]
B = [Fraction("9"), Fraction("15"), Fraction("24")]
EXPECTED = answer(NAMES, A, B)


def check(run):
    return check_answer(run, NAMES, A, B)
