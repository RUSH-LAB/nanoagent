"""Verifier for word-ladder case 006: the start word is not in the dictionary, so no ladder exists (blog to post, ladder.py)."""

from ladder import answer, check_answer

EXPECTED = answer("blog", "post")


def check(run):
    return check_answer(run, EXPECTED)
