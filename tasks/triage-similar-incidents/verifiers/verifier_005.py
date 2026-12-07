"""Use case 005 of triage-similar-incidents: the student's history for seed 5, new incident NEW-5."""

from similar import check as check_answer
from similar import solve

EXPECTED = solve("005", 5, 200, "NEW-5")


def check(run):
    return check_answer(run, EXPECTED)
