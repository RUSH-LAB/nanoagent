"""Use case 004 of library-fines."""

from library import check as check_answer
from library import solve

EXPECTED = solve("004")


def check(run):
    return check_answer(run, EXPECTED)
