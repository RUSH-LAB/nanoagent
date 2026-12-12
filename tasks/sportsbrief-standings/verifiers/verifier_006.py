"""Use case 006 of sportsbrief-standings: the day before a season starts: every team is 0-0, level on everything, and the order is by name."""

from rundate import day, today
from standings import answer, check_answer

# The case's schedule.csv as the run gives it, through the date the prompt names.
EXPECTED = answer("006", day("-1d", today).isoformat(), today)


def check(run):
    return check_answer(run, EXPECTED)
