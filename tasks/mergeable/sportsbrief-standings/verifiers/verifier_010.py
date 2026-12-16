"""Use case 010 of sportsbrief-standings: after the opening weekend the leader is a 1-0 team on point differential, so two 2-0 teams are half a game ahead of it."""

from rundate import day, today
from standings import answer, check_answer

# The case's schedule.csv as the run gives it, through the date the prompt names.
EXPECTED = answer("010", day("-8d>sat+1d", today).isoformat(), today)


def check(run):
    return check_answer(run, EXPECTED)
