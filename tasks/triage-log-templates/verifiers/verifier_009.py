"""Verifier for triage-log-templates case 009: the notify.log the person attached, the spiking error quotes email subjects and a relay address with its port (triage.py)."""

from triage import answer, check_answer

EXPECTED = answer("009", "notify.log")


def check(run):
    return check_answer(run, EXPECTED)
