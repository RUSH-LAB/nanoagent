"""Use case 006 of baseball-elimination-proof: who in the North is out of first, from teams.csv and schedule.csv."""

from race import check as check_race
from race import expected

EXPECTED = expected("006", "North")


def check(run):
    return check_race(run, "006", "North")
