"""Verifier for triage-log-templates case 006: the payments.log the person attached, 1001 lines, the first line after the midpoint is the spiking error (triage.py)."""

from triage import answer, check_answer

EXPECTED = answer("006", "payments.log")


def check(run):
    return check_answer(run, EXPECTED)
