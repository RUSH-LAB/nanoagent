"""Use case 003 of refill-too-soon: a rejected 90-day fill does not move the due date, but the next window uses those 90 days."""

from refill import answer, check_answer

EXPECTED = answer("003")


def check(run):
    return check_answer(run, EXPECTED)
