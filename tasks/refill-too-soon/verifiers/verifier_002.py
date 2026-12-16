"""Use case 002 of refill-too-soon: schedule II, with the early window taken from the previous fill's 30 days rather than the new 90."""

from refill import answer, check_answer

EXPECTED = answer("002")


def check(run):
    return check_answer(run, EXPECTED)
