"""Use case 005 of sportsbrief-changes: ['Ridge Wolves', 'Prairie Bison', 'Summit Foxes'] since 2026-11-10T00:00:00Z."""

from brief import check as check_answer
from brief import solve

# The teams the message follows and its last visit, in UTC.
EXPECTED = solve("005", ['Ridge Wolves', 'Prairie Bison', 'Summit Foxes'], "2026-11-10T00:00:00Z")


def check(run):
    return check_answer(run, EXPECTED)
