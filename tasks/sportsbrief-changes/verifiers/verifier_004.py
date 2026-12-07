"""Use case 004 of sportsbrief-changes: ['Bayou Herons', 'Harbor Lynx'] since 2026-11-04T00:00:00Z."""

from brief import check as check_answer
from brief import solve

# The teams the message follows and its last visit, in UTC.
EXPECTED = solve("004", ['Bayou Herons', 'Harbor Lynx'], "2026-11-04T00:00:00Z")


def check(run):
    return check_answer(run, EXPECTED)
