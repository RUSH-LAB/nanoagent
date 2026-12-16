"""Use case 003 of vc-report-generator: Twitch as of 2026."""

from memo import check as check_answer
from memo import solve

EXPECTED = solve("Twitch", 2026)


def check(run):
    return check_answer(run, EXPECTED)
