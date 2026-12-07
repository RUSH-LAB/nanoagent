"""Use case 002 of av-coin-change: the scout tents, sizes [4, 6] and a total of 23."""

from coins import answer, check_answer

SIZES = [4, 6]
AMOUNT = 23
EXPECTED = answer(SIZES, AMOUNT)


def check(run):
    return check_answer(run, SIZES, AMOUNT)
