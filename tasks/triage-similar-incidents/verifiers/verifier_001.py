"""Use case 001 of triage-similar-incidents: the student's history for seed 1, new incident NEW-2."""

from similar import check as check_answer
from similar import solve

EXPECTED = solve("001", 1, 200, "NEW-2")


def check(run):
    return check_answer(run, EXPECTED)
