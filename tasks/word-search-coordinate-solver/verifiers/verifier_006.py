"""Use case 006: three readings of DRUM, two sharing the same start."""

from wordsearch import check as check_answer
from wordsearch import solve

EXPECTED = solve("006", "band_warmup.txt")


def check(run):
    return check_answer(run, EXPECTED)
