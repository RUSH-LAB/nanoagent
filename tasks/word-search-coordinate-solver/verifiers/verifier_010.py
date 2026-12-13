"""Use case 010: one-letter symbols start and end on the same square."""

from wordsearch import check as check_answer
from wordsearch import solve

EXPECTED = solve("010", "element_hunt.txt")


def check(run):
    return check_answer(run, EXPECTED)
