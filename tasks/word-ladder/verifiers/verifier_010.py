"""Verifier for word-ladder case 010: a seven-word ladder for a running club's newsletter (fast to slow, ladder.py)."""

from ladder import answer, check_answer

EXPECTED = answer("fast", "slow")


def check(run):
    return check_answer(run, EXPECTED)
