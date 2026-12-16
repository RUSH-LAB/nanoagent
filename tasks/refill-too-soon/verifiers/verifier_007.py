"""Use case 007 of refill-too-soon: two fills on one date stay in file order, and a one-day supply has an early window of zero."""

from refill import answer, check_answer

EXPECTED = answer("007")


def check(run):
    return check_answer(run, EXPECTED)
