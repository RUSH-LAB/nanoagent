"""Use case 001 of supplier-invoice-match."""

from match import answer, check_answer

EXPECTED = answer("001")


def check(run):
    return check_answer(run, EXPECTED)
