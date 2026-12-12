"""Verifier for word-ladder case 007: the person's three-word ladder goes through a word that is not in the dictionary (solo to yolk, ladder.py)."""

from ladder import answer, check_answer

EXPECTED = answer("solo", "yolk")


def check(run):
    return check_answer(run, EXPECTED)
