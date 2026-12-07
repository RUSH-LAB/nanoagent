"""Use case 005 of av-coin-change: the old stamps, sizes [1, 15, 25] and a total of 330."""

from coins import answer, check_answer

SIZES = [1, 15, 25]
AMOUNT = 330
EXPECTED = answer(SIZES, AMOUNT)


def check(run):
    return check_answer(run, SIZES, AMOUNT)
