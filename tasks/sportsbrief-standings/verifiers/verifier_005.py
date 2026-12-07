"""Use case 005 of sportsbrief-standings: equal shares won over different games played, a 5-4 record, and later results left out."""

from rundate import day, today
from standings import answer, check_answer

# The case's schedule.csv as the run gives it, through the date the prompt names.
EXPECTED = answer("005", day("-6d", today).isoformat(), today)


def check(run):
    return check_answer(run, EXPECTED)
