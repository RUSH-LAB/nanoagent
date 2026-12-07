"""Use case 007 of mbpp-concept-tagger: MBPP test-split tasks [16, 22, 31, 32, 44, 74, 175, 178, 237, 333]."""

from tagger import answer, check_answer

EXPECTED = answer("007")


def check(run):
    return check_answer(run, "007")
