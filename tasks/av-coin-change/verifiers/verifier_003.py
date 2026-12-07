"""Use case 003 of av-coin-change: the kitchen base units, sizes [30, 40, 60, 80] and a total of 210."""

from coins import answer, check_answer

SIZES = [30, 40, 60, 80]
AMOUNT = 210
EXPECTED = answer(SIZES, AMOUNT)


def check(run):
    return check_answer(run, SIZES, AMOUNT)
