"""Use case 003 of transit-fare-check."""

from fares import check as check_answer
from fares import solve

EXPECTED = solve("003")


def check(run):
    return check_answer(run, EXPECTED)
