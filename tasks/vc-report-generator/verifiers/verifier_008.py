"""Use case 008 of vc-report-generator: Clipboard as of 2026."""

from memo import check as check_answer
from memo import solve

EXPECTED = solve("Clipboard", 2026)


def check(run):
    return check_answer(run, EXPECTED)
