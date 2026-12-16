"""Use case 004 of vc-report-generator: Benchling as of 2026."""

from memo import check as check_answer
from memo import solve

EXPECTED = solve("Benchling", 2026)


def check(run):
    return check_answer(run, EXPECTED)
