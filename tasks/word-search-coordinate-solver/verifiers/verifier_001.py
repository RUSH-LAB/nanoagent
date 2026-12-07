"""Use case 001 of word-search-coordinate-solver: ocean animals."""

from wordsearch import check as check_answer
from wordsearch import solve

EXPECTED = solve("001", "ocean_animals.txt")


def check(run):
    return check_answer(run, EXPECTED)
