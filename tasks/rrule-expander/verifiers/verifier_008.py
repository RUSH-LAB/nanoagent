"""Use case 008 of rrule-expander: every five days until noon on April 14, so that evening's feeding is past UNTIL; the days asked about are April 2027."""

from occurrences import check as check_answer
from occurrences import solve

# The days the message asks about, both whole.
EXPECTED = solve("008", "seedlings.ics", "20270401", "20270430")


def check(run):
    return check_answer(run, EXPECTED)
