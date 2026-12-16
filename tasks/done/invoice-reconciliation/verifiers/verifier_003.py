"""Use case 003 of invoice-reconciliation."""

from ledger import answer, check_answer

EXPECTED = answer("003")


def check(run):
    return check_answer(run, "003")
