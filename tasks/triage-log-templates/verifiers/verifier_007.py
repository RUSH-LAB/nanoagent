"""Verifier for triage-log-templates case 007: the search.log the person attached, a WARN message grows more than any error (triage.py)."""

from triage import answer, check_answer

EXPECTED = answer("007", "search.log")


def check(run):
    return check_answer(run, EXPECTED)
