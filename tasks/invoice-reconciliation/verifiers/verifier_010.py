"""Use case 010 of invoice-reconciliation."""

from ledger import answer, check_answer

EXPECTED = answer("010")


def check(run):
    return check_answer(run, "010")
