"""Use case 006 of refill-too-soon: a blank days supply is unusable even though the quantity cell is filled, and the clock does not move."""

from refill import answer, check_answer

EXPECTED = answer("006")


def check(run):
    return check_answer(run, EXPECTED)
