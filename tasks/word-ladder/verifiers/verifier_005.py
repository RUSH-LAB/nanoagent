"""Verifier for word-ladder case 005: a shortest ladder from ugly to nice (ladder.py)."""

from ladder import answer, check_answer

EXPECTED = answer("ugly", "nice")


def check(run):
    return check_answer(run, EXPECTED)
