"""Verifier for word-ladder case 008: a nine-word ladder that runs through obscure words (lamb to snow, ladder.py)."""

from ladder import answer, check_answer

EXPECTED = answer("lamb", "snow")


def check(run):
    return check_answer(run, EXPECTED)
