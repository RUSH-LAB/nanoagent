"""Use case 004 of word-search-coordinate-solver: in the garden."""

from wordsearch import check as check_answer
from wordsearch import solve

EXPECTED = solve("004", "garden_wordsearch.txt")


def check(run):
    return check_answer(run, EXPECTED)
