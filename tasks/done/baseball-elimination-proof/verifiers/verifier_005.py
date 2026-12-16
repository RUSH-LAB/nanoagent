"""Use case 005 of baseball-elimination-proof: who in the South is out of first, from teams.csv and schedule.csv."""

from race import check as check_race
from race import expected

EXPECTED = expected("005", "South")


def check(run):
    return check_race(run, "005", "South")
