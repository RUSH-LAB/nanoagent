"""Use case 004 of ftr-city-pair-fare-selection: the student's scenario catania-port-visit."""

from fares import check as check_answer
from fares import solve

EXPECTED = solve("004")


def check(run):
    return check_answer(run, EXPECTED)
