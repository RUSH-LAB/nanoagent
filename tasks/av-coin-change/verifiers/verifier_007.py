"""Use case 007 of av-coin-change: party bags in packs of 6, 10 and 15 for exactly 23 children, which no mix makes."""

from coins import answer, check_answer

SIZES = [6, 10, 15]
AMOUNT = 23
EXPECTED = answer(SIZES, AMOUNT)


def check(run):
    return check_answer(run, SIZES, AMOUNT)
