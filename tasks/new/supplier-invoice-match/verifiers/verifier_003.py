"""Use case 003 of supplier-invoice-match."""

from match import answer, check_answer

EXPECTED = answer("003")


def check(run):
    return check_answer(run, EXPECTED)
