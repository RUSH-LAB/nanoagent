"""Verifier for triage-log-templates case 010: the media.log the person attached, the spiking error carries a hexadecimal job id (triage.py)."""

from triage import answer, check_answer

EXPECTED = answer("010", "media.log")


def check(run):
    return check_answer(run, EXPECTED)
