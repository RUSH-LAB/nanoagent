"""Use case 003 of mbpp-concept-tagger: MBPP test-split tasks [75, 161, 88, 84, 27, 41]."""

from tagger import answer, check_answer

EXPECTED = answer("003")


def check(run):
    return check_answer(run, "003")
