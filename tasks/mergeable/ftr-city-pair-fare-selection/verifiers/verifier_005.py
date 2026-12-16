"""Use case 005 of ftr-city-pair-fare-selection: the student's scenario boulder-calibration-check."""

from fares import check as check_answer
from fares import solve

EXPECTED = solve("005")


def check(run):
    return check_answer(run, EXPECTED)
