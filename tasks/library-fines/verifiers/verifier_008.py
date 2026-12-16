"""Use case 008 of library-fines."""

from library import check as check_answer
from library import solve

EXPECTED = solve("008")


def check(run):
    return check_answer(run, EXPECTED)
