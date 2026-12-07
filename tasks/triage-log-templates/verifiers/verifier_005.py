"""Verifier for triage-log-templates case 005: the student's log for seed 19, 600 lines (triage.py)."""

from triage import answer, check_answer

EXPECTED = answer("005", "prod.log")


def check(run):
    return check_answer(run, EXPECTED)
