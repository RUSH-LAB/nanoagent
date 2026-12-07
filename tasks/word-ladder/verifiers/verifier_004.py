"""Verifier for word-ladder case 004: a shortest ladder from aqua to hurl (ladder.py)."""

from ladder import answer, check_answer

EXPECTED = answer("aqua", "hurl")


def check(run):
    return check_answer(run, EXPECTED)
