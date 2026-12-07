"""Use case 002 of ftr-city-pair-fare-selection: the student's scenario tokyo-standards-session."""

from fares import check as check_answer
from fares import solve

EXPECTED = solve("002")


def check(run):
    return check_answer(run, EXPECTED)
