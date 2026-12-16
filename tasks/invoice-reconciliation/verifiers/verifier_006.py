"""Use case 006 of invoice-reconciliation."""

from ledger import answer, check_answer

EXPECTED = answer("006")


def check(run):
    return check_answer(run, "006")
