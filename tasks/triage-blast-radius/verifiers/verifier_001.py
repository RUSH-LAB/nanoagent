"""Use case 001 of triage-blast-radius: the student's log for seed 7, 12000 requests."""

from radius import check as check_answer
from radius import solve

EXPECTED = solve("001", 7, 12000)


def check(run):
    return check_answer(run, EXPECTED)
