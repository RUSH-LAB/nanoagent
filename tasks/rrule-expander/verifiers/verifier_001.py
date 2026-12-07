"""Use case 001 of rrule-expander: Wheel throwing for beginners."""

from occurrences import check as check_answer
from occurrences import solve

# The days the message asks about, both whole.
EXPECTED = solve("001", "pottery.ics", "20260108", "20260131")


def check(run):
    return check_answer(run, EXPECTED)
