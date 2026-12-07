"""Use case 004 of av-coin-change: the rugby score, sizes [3, 5, 7] and a total of 41."""

from coins import answer, check_answer

SIZES = [3, 5, 7]
AMOUNT = 41
EXPECTED = answer(SIZES, AMOUNT)


def check(run):
    return check_answer(run, SIZES, AMOUNT)
