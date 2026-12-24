"""Use case 004 of triage-blast-radius: the student's log for seed 41, 18000 requests."""

from radius import check as check_answer
from radius import solve

EXPECTED = solve("004", 41, 18000)


def check(run):
    return check_answer(run, EXPECTED)
