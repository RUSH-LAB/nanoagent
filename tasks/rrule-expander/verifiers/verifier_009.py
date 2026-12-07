"""Use case 009 of rrule-expander: every nine days since March 2025 with no end; the days asked about are January 2027."""

from occurrences import check as check_answer
from occurrences import solve

# The days the message asks about, both whole.
EXPECTED = solve("009", "inhaler.ics", "20270101", "20270131")


def check(run):
    return check_answer(run, EXPECTED)
