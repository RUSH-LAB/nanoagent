"""Use case 010 of rrule-expander: a weekly class starting mid-month, three sessions in all; the days asked about are September 2027."""

from occurrences import check as check_answer
from occurrences import solve

# The days the message asks about, both whole.
EXPECTED = solve("010", "spanish.ics", "20270901", "20270930")


def check(run):
    return check_answer(run, EXPECTED)
