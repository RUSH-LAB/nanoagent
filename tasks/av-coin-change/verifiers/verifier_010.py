"""Use case 010 of av-coin-change: 31 people in full canoes of 2, 3 and 10 seats."""

from coins import answer, check_answer

SIZES = [2, 3, 10]
AMOUNT = 31
EXPECTED = answer(SIZES, AMOUNT)


def check(run):
    return check_answer(run, SIZES, AMOUNT)
