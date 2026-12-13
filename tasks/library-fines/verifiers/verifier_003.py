"""Use case 003 of library-fines."""

from library import check as check_answer
from library import solve

EXPECTED = solve("003")


def check(run):
    return check_answer(run, EXPECTED)
