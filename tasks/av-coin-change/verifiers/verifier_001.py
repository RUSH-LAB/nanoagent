"""Use case 001 of av-coin-change: the cupcake boxes, sizes [9, 14, 20] and a total of 101."""

from coins import answer, check_answer

SIZES = [9, 14, 20]
AMOUNT = 101
EXPECTED = answer(SIZES, AMOUNT)


def check(run):
    return check_answer(run, SIZES, AMOUNT)
