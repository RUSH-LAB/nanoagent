"""Use case 009 of refill-too-soon: the rows are not in date order, so the earliest row in the file is not the first fill."""

from refill import answer, check_answer

EXPECTED = answer("009")


def check(run):
    return check_answer(run, EXPECTED)
