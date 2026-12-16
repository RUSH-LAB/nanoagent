"""Use case 008: the printed word bank does not belong to this grid."""

from wordsearch import check as check_answer
from wordsearch import solve

EXPECTED = solve("008", "rainy_day_handout.txt")


def check(run):
    return check_answer(run, EXPECTED)
