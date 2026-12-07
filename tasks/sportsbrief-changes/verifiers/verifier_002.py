"""Use case 002 of sportsbrief-changes: ['Summit Foxes'] since 2026-11-12T10:00:00Z."""

from brief import check as check_answer
from brief import solve

# The teams the message follows and its last visit, in UTC.
EXPECTED = solve("002", ['Summit Foxes'], "2026-11-12T10:00:00Z")


def check(run):
    return check_answer(run, EXPECTED)
