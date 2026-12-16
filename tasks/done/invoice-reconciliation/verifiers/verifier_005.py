"""Use case 005 of invoice-reconciliation."""

from ledger import answer, check_answer

EXPECTED = answer("005")


def check(run):
    return check_answer(run, "005")
