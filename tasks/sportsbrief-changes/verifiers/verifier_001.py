"""Use case 001 of sportsbrief-changes: ['Harbor Lynx', 'Delta Otters'] since 2026-11-03T00:00:00Z."""

from brief import check as check_answer
from brief import solve

# The teams the message follows and its last visit, in UTC.
EXPECTED = solve("001", ['Harbor Lynx', 'Delta Otters'], "2026-11-03T00:00:00Z")


def check(run):
    return check_answer(run, EXPECTED)
