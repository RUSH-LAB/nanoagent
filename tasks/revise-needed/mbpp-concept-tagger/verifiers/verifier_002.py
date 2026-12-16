"""Use case 002 of mbpp-concept-tagger: MBPP test-split tasks [277, 465, 42, 19, 15]."""

from tagger import answer, check_answer

EXPECTED = answer("002")


def check(run):
    return check_answer(run, "002")
