"""Use case 005 of triage-blast-radius: the student's log for seed 58, 10000 requests."""

from radius import check as check_answer
from radius import solve

EXPECTED = solve("005", 58, 10000)


def check(run):
    return check_answer(run, EXPECTED)
