"""Use case 004 of supplier-invoice-match."""

from match import answer, check_answer

EXPECTED = answer("004")


def check(run):
    return check_answer(run, EXPECTED)
