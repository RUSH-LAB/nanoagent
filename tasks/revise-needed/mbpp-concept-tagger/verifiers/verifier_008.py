"""Use case 008 of mbpp-concept-tagger: MBPP test-split tasks [35, 52, 64, 80]."""

from tagger import answer, check_answer

EXPECTED = answer("008")


def check(run):
    return check_answer(run, "008")
