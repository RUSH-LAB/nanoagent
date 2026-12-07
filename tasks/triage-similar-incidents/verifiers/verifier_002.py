"""Use case 002 of triage-similar-incidents: the student's history for seed 2, new incident NEW-1."""

from similar import check as check_answer
from similar import solve

EXPECTED = solve("002", 2, 200, "NEW-1")


def check(run):
    return check_answer(run, EXPECTED)
