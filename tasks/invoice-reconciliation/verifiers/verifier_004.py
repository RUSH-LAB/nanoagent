"""Use case 004 of invoice-reconciliation."""

from ledger import answer, check_answer

EXPECTED = answer("004")


def check(run):
    return check_answer(run, "004")
