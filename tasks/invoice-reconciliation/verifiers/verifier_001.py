"""Use case 001 of invoice-reconciliation."""

from ledger import answer, check_answer

EXPECTED = answer("001")


def check(run):
    return check_answer(run, "001")
