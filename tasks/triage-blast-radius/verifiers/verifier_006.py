"""Use case 006 of triage-blast-radius: two endpoints tie for the most users; the log for seed 106, 14000 requests."""

from radius import check as check_answer
from radius import solve

EXPECTED = solve("006", 106, 14000)


def check(run):
    return check_answer(run, EXPECTED)
