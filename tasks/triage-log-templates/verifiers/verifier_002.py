"""Verifier for triage-log-templates case 002: the student's log for seed 9, 500 lines (triage.py)."""

from triage import answer, check_answer

EXPECTED = answer("002", "app.log")


def check(run):
    return check_answer(run, EXPECTED)
