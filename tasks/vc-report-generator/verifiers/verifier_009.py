"""Use case 009 of vc-report-generator: Embark Trucks as of 2019."""

from memo import check as check_answer
from memo import solve

EXPECTED = solve("Embark Trucks", 2019)


def check(run):
    return check_answer(run, EXPECTED)
