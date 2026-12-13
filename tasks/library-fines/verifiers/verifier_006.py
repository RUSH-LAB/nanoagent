"""Use case 006 of library-fines."""

from library import check as check_answer
from library import solve

EXPECTED = solve("006")


def check(run):
    return check_answer(run, EXPECTED)
