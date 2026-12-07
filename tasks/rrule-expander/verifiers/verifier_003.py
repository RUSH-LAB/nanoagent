"""Use case 003 of rrule-expander: Water the ferns."""

from occurrences import check as check_answer
from occurrences import solve

# The days the message asks about, both whole.
EXPECTED = solve("003", "watering.ics", "20260301", "20260331")


def check(run):
    return check_answer(run, EXPECTED)
