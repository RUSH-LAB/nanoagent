"""Use case 003 of triage-similar-incidents: the student's history for seed 3, new incident NEW-3."""

from similar import check as check_answer
from similar import solve

EXPECTED = solve("003", 3, 200, "NEW-3")


def check(run):
    return check_answer(run, EXPECTED)
