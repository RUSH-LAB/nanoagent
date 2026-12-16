"""Use case 005 of refill-too-soon: two patients and two drugs, with the same person matched when only the capital letters differ."""

from refill import answer, check_answer

EXPECTED = answer("005")


def check(run):
    return check_answer(run, EXPECTED)
