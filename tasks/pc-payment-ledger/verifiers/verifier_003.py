"""Use case 003 of pc-payment-ledger: the November close, with a takeback posted on 2 December."""

from ledger import check_ledger, expected

# What the message says: the date the books close.
CLOSE = "2026-11-30"
EXPECTED = expected("003", CLOSE)


def check(run):
    return check_ledger(run, EXPECTED)
