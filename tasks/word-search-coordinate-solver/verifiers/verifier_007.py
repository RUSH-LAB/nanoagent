"""Use case 007: a word cannot wrap across the edge of a bookmark."""

from wordsearch import check as check_answer
from wordsearch import solve

EXPECTED = solve("007", "trail_bookmark.txt")


def check(run):
    return check_answer(run, EXPECTED)
