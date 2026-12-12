"""Use case 010 of mbpp-concept-tagger: MBPP test-split tasks [49, 115, 123, 154, 196, 200, 221, 298, 340, 361]."""

from tagger import answer, check_answer

EXPECTED = answer("010")


def check(run):
    return check_answer(run, "010")
