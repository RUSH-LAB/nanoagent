"""Use case 002 of baseball-elimination-proof: who in the South is out of first, from teams.csv and schedule.csv."""

from race import check as check_race
from race import expected

EXPECTED = expected("002", "South")


def check(run):
    return check_race(run, "002", "South")
