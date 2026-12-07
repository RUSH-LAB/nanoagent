"""Use case 001 of rrule-expander: Wheel throwing for beginners, from the 5th of the month after next; the days asked about run from its 8th to its end."""

from occurrences import check as check_answer
from occurrences import solve
from rundate import day, render, today

# The days the message asks about, both whole, as the run's date gives them.
EXPECTED = solve("001", "pottery.ics", day("+2m+7d", today).strftime("%Y%m%d"), day("+3m-1d", today).strftime("%Y%m%d"), lambda text: render(text, today))


def check(run):
    return check_answer(run, EXPECTED)
