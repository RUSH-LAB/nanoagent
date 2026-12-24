"""Use case 003 of triage-blast-radius: the student's log for seed 23, 9000 requests."""

from radius import check as check_answer
from radius import solve

EXPECTED = solve("003", 23, 9000)


def check(run):
    return check_answer(run, EXPECTED)
