"""Use case 004 of mbpp-concept-tagger: MBPP test-split tasks [96, 73, 114, 508, 342, 21]."""

from tagger import answer, check_answer

EXPECTED = answer("004")


def check(run):
    return check_answer(run, "004")
