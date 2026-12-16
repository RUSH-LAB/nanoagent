"""Use case 002 of invoice-reconciliation."""

from ledger import answer, check_answer

EXPECTED = answer("002")


def check(run):
    return check_answer(run, "002")
