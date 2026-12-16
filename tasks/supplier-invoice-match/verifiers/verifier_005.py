"""Use case 005 of supplier-invoice-match."""

from match import answer, check_answer

EXPECTED = answer("005")


def check(run):
    return check_answer(run, EXPECTED)
