"""Use case 007 of triage-blast-radius: most users were hit on several endpoints of one flow; the log for seed 217, 16000 requests."""

from radius import check as check_answer
from radius import solve

EXPECTED = solve("007", 217, 16000)


def check(run):
    return check_answer(run, EXPECTED)
