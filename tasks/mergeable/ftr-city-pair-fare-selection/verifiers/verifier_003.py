"""Use case 003 of ftr-city-pair-fare-selection: the student's scenario chicago-review."""

from fares import check as check_answer
from fares import solve

EXPECTED = solve("003")


def check(run):
    return check_answer(run, EXPECTED)
