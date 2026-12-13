"""Use case 009: reverse-word pairs share cells but swap endpoints."""

from wordsearch import check as check_answer
from wordsearch import solve

EXPECTED = solve("009", "reverse_pairs.txt")


def check(run):
    return check_answer(run, EXPECTED)
