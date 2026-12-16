"""Use case 008 of invoice-reconciliation."""

from ledger import answer, check_answer

EXPECTED = answer("008")


def check(run):
    return check_answer(run, "008")
