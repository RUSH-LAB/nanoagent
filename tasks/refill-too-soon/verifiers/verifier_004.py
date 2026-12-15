"""Use case 004 of refill-too-soon: an allowed early refill keeps the leftover days, so the following fill is still too soon."""

from refill import answer, check_answer

EXPECTED = answer("004")


def check(run):
    return check_answer(run, EXPECTED)
