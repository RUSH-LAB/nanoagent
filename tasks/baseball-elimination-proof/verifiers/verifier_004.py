"""Use case 004 of baseball-elimination-proof: who in the North is out of first, from teams.csv and schedule.csv."""

from race import check as check_race
from race import expected

EXPECTED = expected("004", "North")


def check(run):
    return check_race(run, "004", "North")
