"""Use case 009 of mbpp-concept-tagger: MBPP test-split tasks [62, 93, 103, 127, 152, 162, 187, 374]."""

from tagger import answer, check_answer

EXPECTED = answer("009")


def check(run):
    return check_answer(run, "009")
