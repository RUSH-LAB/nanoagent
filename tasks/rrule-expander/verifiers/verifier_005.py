"""Use case 005 of rrule-expander: Shock the pool."""

from occurrences import check as check_answer
from occurrences import solve

# The days the message asks about, both whole.
EXPECTED = solve("005", "pool.ics", "20280201", "20280331")


def check(run):
    return check_answer(run, EXPECTED)
