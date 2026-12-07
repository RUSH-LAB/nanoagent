"""Use case 001 of ftr-city-pair-fare-selection: the student's scenario denver-aquifer-panel."""

from fares import check as check_answer
from fares import solve

EXPECTED = solve("001")


def check(run):
    return check_answer(run, EXPECTED)
