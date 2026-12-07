"""Use case 004 of sportsbrief-standings: postponements leave a team with a negative games-behind figure."""

from rundate import day, today
from standings import answer, check_answer

# The case's schedule.csv as the run gives it, through the date the prompt names.
EXPECTED = answer("004", day("-1d", today).isoformat(), today)


def check(run):
    return check_answer(run, EXPECTED)
