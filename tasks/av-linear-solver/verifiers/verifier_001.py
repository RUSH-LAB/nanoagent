"""Use case 001 of av-linear-solver: the coffee run receipts, the facts its prompt states as A x = b."""

from fractions import Fraction

from linear import answer, check_answer

NAMES = ['latte', 'croissant', 'orange juice']
A = [[2, 1, 1], [1, 2, 2], [3, 0, 1]]
B = [Fraction("15.75"), Fraction("18"), Fraction("17")]
EXPECTED = answer(NAMES, A, B)


def check(run):
    return check_answer(run, NAMES, A, B)
