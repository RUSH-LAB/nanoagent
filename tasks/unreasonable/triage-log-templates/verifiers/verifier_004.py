"""Verifier for triage-log-templates case 004: the app.log the person attached (triage.py)."""

from triage import answer, check_answer

EXPECTED = answer("004", "app.log")


def check(run):
    return check_answer(run, EXPECTED)
