"""Use case 010 of triage-blast-radius: a few dozen users retried one endpoint hundreds of times; the log for seed 510, 13000 requests."""

from radius import check as check_answer
from radius import solve

EXPECTED = solve("010", 510, 13000)


def check(run):
    return check_answer(run, EXPECTED)
