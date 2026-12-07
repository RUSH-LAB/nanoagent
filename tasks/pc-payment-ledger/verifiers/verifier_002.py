"""Use case 002 of pc-payment-ledger: the September close: a claim paid twice, and a claim with nothing posted."""

from ledger import check_ledger, expected

# What the message says: the date the books close.
CLOSE = "2026-09-30"
EXPECTED = expected("002", CLOSE)


def check(run):
    return check_ledger(run, EXPECTED)
