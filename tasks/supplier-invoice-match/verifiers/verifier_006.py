"""Use case 006 of supplier-invoice-match."""

from match import answer, check_answer

EXPECTED = answer("006")


def check(run):
    return check_answer(run, EXPECTED)
