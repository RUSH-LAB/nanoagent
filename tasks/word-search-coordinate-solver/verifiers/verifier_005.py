"""Use case 005 of word-search-coordinate-solver: find the states."""

from wordsearch import check as check_answer
from wordsearch import solve

EXPECTED = solve("005", "states_15x15.txt")


def check(run):
    return check_answer(run, EXPECTED)
