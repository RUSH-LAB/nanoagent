"""Use case 001 of refill-too-soon: one drug, a refill before the early window, one on the eligible day, and one on the new due date."""

from refill import answer, check_answer

EXPECTED = answer("001")


def check(run):
    return check_answer(run, EXPECTED)
