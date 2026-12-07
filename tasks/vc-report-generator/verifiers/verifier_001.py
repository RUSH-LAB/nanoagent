"""Use case 001 of vc-report-generator: Amplitude as of 2026."""

from memo import check as check_answer
from memo import solve

EXPECTED = solve("Amplitude", 2026)


def check(run):
    return check_answer(run, EXPECTED)
