"""Use case 004 of rrule-expander: Morning bootcamp."""

from occurrences import check as check_answer
from occurrences import solve

# The days the message asks about, both whole.
EXPECTED = solve("004", "bootcamp.ics", "20260413", "20260419")


def check(run):
    return check_answer(run, EXPECTED)
