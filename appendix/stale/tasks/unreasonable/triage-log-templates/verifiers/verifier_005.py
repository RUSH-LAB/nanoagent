"""Verifier for triage-log-templates case 005: the prod.log the person attached (triage.py)."""

from triage import answer, check_answer

EXPECTED = answer("005", "prod.log")


def check(run):
    return check_answer(run, EXPECTED)
