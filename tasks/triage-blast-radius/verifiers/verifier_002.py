"""Use case 002 of triage-blast-radius: the student's log for seed 19, 15000 requests."""

from radius import check as check_answer
from radius import solve

EXPECTED = solve("002", 19, 15000)


def check(run):
    return check_answer(run, EXPECTED)
