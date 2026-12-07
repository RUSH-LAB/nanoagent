"""Use case 004 of pc-payment-ledger: a June-claims reconciliation as of 31 July 2026: a denied claim and a recoupment."""

from ledger import check_ledger, expected

# What the message says: the date the books close.
CLOSE = "2026-07-31"
EXPECTED = expected("004", CLOSE)


def check(run):
    return check_ledger(run, EXPECTED)
