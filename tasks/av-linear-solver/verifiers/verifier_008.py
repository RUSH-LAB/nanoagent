"""Use case 008 of av-linear-solver: ticket prices from three nights' takings that contradict each other, so none."""

from fractions import Fraction

from linear import answer, check_answer

NAMES = ["adult", "child", "concession"]
A = [[40, 25, 15], [35, 30, 20], [75, 55, 35]]
B = [Fraction("890"), Fraction("860"), Fraction("1700")]
EXPECTED = answer(NAMES, A, B)


def check(run):
    return check_answer(run, NAMES, A, B)
