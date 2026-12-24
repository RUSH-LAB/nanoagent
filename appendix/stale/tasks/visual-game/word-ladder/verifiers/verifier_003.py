"""Verifier for word-ladder case 003: a shortest ladder from fish to bird (ladder.py)."""

from ladder import answer, check_answer

EXPECTED = answer("fish", "bird", ['fish', 'fist', 'gist', 'girt', 'gird', 'bird'])


def check(run):
    return check_answer(run, EXPECTED)
