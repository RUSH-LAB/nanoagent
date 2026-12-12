"""Use case 008 of supplier-invoice-match."""

from match import answer, check_answer

EXPECTED = answer("008")


def check(run):
    return check_answer(run, EXPECTED)
