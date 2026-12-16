"""Use case 009 of supplier-invoice-match."""

from match import answer, check_answer

EXPECTED = answer("009")


def check(run):
    return check_answer(run, EXPECTED)
