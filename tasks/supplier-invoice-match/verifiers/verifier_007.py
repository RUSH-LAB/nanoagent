"""Use case 007 of supplier-invoice-match."""

from match import answer, check_answer

EXPECTED = answer("007")


def check(run):
    return check_answer(run, EXPECTED)
