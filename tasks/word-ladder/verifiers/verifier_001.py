"""Verifier for word-ladder case 001: a shortest ladder from love to hate (ladder.py)."""

from ladder import answer, check_answer

EXPECTED = answer("love", "hate")


def check(run):
    return check_answer(run, EXPECTED)
