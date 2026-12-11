"""Use case 007 of av-linear-solver: fruit prices from three totals, the third the sum of the first two, so many solutions."""

from fractions import Fraction

from linear import answer, check_answer

NAMES = ["apples", "pears", "plums"]
A = [[3, 2, 1], [1, 1, 2], [4, 3, 3]]
B = [Fraction("14.50"), Fraction("9.20"), Fraction("23.70")]
EXPECTED = answer(NAMES, A, B)


def check(run):
    return check_answer(run, NAMES, A, B)
