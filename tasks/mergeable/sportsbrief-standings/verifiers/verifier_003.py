"""Use case 003 of sportsbrief-standings: a team with no games yet is 0-0 and ranks above winless teams with a negative differential."""

from rundate import day, today
from standings import answer, check_answer

# The case's schedule.csv as the run gives it, through the date the prompt names.
EXPECTED = answer("003", day("-7d>tue", today).isoformat(), today)


def check(run):
    return check_answer(run, EXPECTED)
