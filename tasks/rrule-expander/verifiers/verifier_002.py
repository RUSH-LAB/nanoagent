"""Use case 002 of rrule-expander: Take antibiotics."""

from occurrences import check as check_answer
from occurrences import solve

# The days the message asks about, both whole.
EXPECTED = solve("002", "reminder.ics", "20260309", "20260320")


def check(run):
    return check_answer(run, EXPECTED)
