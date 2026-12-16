"""Use case 006 of mbpp-concept-tagger: six hand-written intro-course homework solutions, with the assignment sheet beside them."""

from tagger import answer, check_answer

EXPECTED = answer("006")


def check(run):
    return check_answer(run, "006")
