"""Use case 002 of word-search-coordinate-solver: classroom pets."""

from wordsearch import check as check_answer
from wordsearch import solve

EXPECTED = solve("002", "pets_puzzle.txt")


def check(run):
    return check_answer(run, EXPECTED)
