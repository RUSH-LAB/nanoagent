"""Verifier for triage-log-templates case 001: the student's log for seed 4, 500 lines (triage.py)."""

from triage import answer, check_answer

EXPECTED = answer("001", "app.log")


def check(run):
    return check_answer(run, EXPECTED)
