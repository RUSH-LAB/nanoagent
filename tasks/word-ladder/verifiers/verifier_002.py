"""Verifier for word-ladder case 002: a shortest ladder from lion to bear (ladder.py)."""

from ladder import answer, check_answer

EXPECTED = answer("lion", "bear", ['lion', 'loon', 'loan', 'lean', 'bean', 'bear'])


def check(run):
    return check_answer(run, EXPECTED)
