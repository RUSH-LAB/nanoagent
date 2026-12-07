"""Verifier for triage-log-templates case 003: the student's log for seed 14, 600 lines (triage.py)."""

from triage import answer, check_answer

EXPECTED = answer("003", "orders-incident.log")


def check(run):
    return check_answer(run, EXPECTED)
