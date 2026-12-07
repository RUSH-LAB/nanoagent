"""Verifier for word-ladder case 002: a shortest ladder from head to tail (ladder.py)."""

from ladder import answer, check_answer

EXPECTED = answer("head", "tail")


def check(run):
    return check_answer(run, EXPECTED)
