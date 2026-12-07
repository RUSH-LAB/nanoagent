"""Use case 001 of sportsbrief-standings: the student's 2026 season: ties on record and point differential broken by name."""

from rundate import day, today
from standings import answer, check_answer

# The case's schedule.csv as the run gives it, through the date the prompt names.
EXPECTED = answer("001", day("-4d", today).isoformat(), today)


def check(run):
    return check_answer(run, EXPECTED)
