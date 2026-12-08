"""Use case 006 of rrule-expander: a folded Outlook invite every third day, its UNTIL exactly at an occurrence; the days asked about are July 2027."""

from occurrences import check as check_answer
from occurrences import solve

# The days the message asks about, both whole.
EXPECTED = solve("006", "standup.ics", "20270701", "20270731")


def check(run):
    return check_answer(run, EXPECTED)
