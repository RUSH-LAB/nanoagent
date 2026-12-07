"""Use case 003 of deadlock-doctor: one deadlock whose sessions are all protected, beside one that could be broken."""

from snapshot import check_answer, expected

# The applications the message says must never be killed.
PROTECTED = {"ledger-writer", "payments-api"}
EXPECTED = expected("003", PROTECTED)


def check(run):
    return check_answer(run, EXPECTED)
