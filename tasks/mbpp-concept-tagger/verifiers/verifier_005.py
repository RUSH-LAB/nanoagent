"""Use case 005 of mbpp-concept-tagger: MBPP test-split tasks [38, 130, 43, 417, 121, 17, 61]."""

from tagger import answer, check_answer

EXPECTED = answer("005")


def check(run):
    return check_answer(run, "005")
