"""Use case 003 of rrule-expander: Water the ferns, every four days from the 4th of the month after next, minus 76 days."""

from occurrences import check as check_answer
from occurrences import solve
from rundate import day, render, today

# The month the message asks about, the month after next (no year said), both ends whole.
EXPECTED = solve("003", "watering.ics", day("+2m", today).strftime("%Y%m%d"), day("+3m-1d", today).strftime("%Y%m%d"), lambda text: render(text, today))


def check(run):
    return check_answer(run, EXPECTED)
