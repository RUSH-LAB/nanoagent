"""Use case 004 of triage-similar-incidents: the student's history for seed 4, new incident NEW-4."""

from similar import check as check_answer
from similar import solve

EXPECTED = solve("004", 4, 200, "NEW-4")


def check(run):
    return check_answer(run, EXPECTED)
