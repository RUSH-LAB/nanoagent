"""Use case 010 of supplier-invoice-match."""

from match import answer, check_answer

EXPECTED = answer("010")


def check(run):
    return check_answer(run, EXPECTED)
