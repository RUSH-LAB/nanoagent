"""Use case 004 of rrule-expander: Morning bootcamp, five days from the Monday the week before the week asked about."""

from occurrences import check as check_answer
from occurrences import solve
from rundate import day, render, today

# The days the message asks about, both whole, as the run's date gives them.
EXPECTED = solve("004", "bootcamp.ics", day("+14d>mon", today).strftime("%Y%m%d"), day("+14d>mon+6d", today).strftime("%Y%m%d"), lambda text: render(text, today))


def check(run):
    return check_answer(run, EXPECTED)
