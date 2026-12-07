"""Use case 003 of word-search-coordinate-solver: words that read both ways."""

from wordsearch import check as check_answer
from wordsearch import solve

EXPECTED = solve("003", "palindromes.txt")


def check(run):
    return check_answer(run, EXPECTED)
