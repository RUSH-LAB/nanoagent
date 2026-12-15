"""Use case 007 of invoice-reconciliation."""

from ledger import answer, check_answer

EXPECTED = answer("007")


def check(run):
    return check_answer(run, "007")
