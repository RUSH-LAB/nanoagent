"""Use case 001 of mbpp-concept-tagger: MBPP test-split tasks [11, 37, 13, 28, 12]."""

from tagger import answer, check_answer

EXPECTED = answer("001")


def check(run):
    return check_answer(run, "001")
