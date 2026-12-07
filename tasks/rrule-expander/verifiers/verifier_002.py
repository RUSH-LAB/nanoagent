"""Use case 002 of rrule-expander: Take antibiotics, daily until a week from today; the days asked about end on the UNTIL day."""

from occurrences import check as check_answer
from occurrences import solve
from rundate import day, render, today

# The days the message asks about, both whole, as the run's date gives them.
EXPECTED = solve("002", "reminder.ics", day("+3d", today).strftime("%Y%m%d"), day("+7d", today).strftime("%Y%m%d"), lambda text: render(text, today))


def check(run):
    return check_answer(run, EXPECTED)
