"""Use case 010 of baseball-elimination-proof: who in the North is out of first, from teams.csv and schedule.csv."""

from race import check as check_race
from race import expected

EXPECTED = expected("010", "North")


def check(run):
    return check_race(run, "010", "North")
