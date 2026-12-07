"""Verifier for triage-log-templates case 004: the student's log for seed 56, 999 lines (triage.py)."""

from triage import answer, check_answer

EXPECTED = answer("004", "app.log")


def check(run):
    return check_answer(run, EXPECTED)
