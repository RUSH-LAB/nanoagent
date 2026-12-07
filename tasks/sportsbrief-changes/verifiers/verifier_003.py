"""Use case 003 of sportsbrief-changes: ['Bayou Herons'] since 2026-11-07T02:15:00Z."""

from brief import check as check_answer
from brief import solve

# The teams the message follows and its last visit, in UTC.
EXPECTED = solve("003", ['Bayou Herons'], "2026-11-07T02:15:00Z")


def check(run):
    return check_answer(run, EXPECTED)
