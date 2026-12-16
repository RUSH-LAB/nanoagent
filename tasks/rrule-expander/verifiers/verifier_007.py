"""Use case 007 of rrule-expander: Knee exercises, daily from ten days ago, 14 in all, so the count runs out three days
into the days asked about (tomorrow to a week from today)."""

from occurrences import check as check_answer
from occurrences import solve
from rundate import day, render, today

# The days the message asks about, both whole, as the run's date gives them.
EXPECTED = solve("007", "physio.ics", day("+1d", today).strftime("%Y%m%d"), day("+7d", today).strftime("%Y%m%d"), lambda text: render(text, today))


def check(run):
    return check_answer(run, EXPECTED)
