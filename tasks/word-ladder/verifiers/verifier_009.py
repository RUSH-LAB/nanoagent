"""Verifier for word-ladder case 009: a six-word ladder between two everyday words (zoom to text, ladder.py)."""

from ladder import answer, check_answer

EXPECTED = answer("zoom", "text")


def check(run):
    return check_answer(run, EXPECTED)
