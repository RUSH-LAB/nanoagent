"""Use case 002 of supplier-invoice-match."""

from match import answer, check_answer

EXPECTED = answer("002")


def check(run):
    return check_answer(run, EXPECTED)
