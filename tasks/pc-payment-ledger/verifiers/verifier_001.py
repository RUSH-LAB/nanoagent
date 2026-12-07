"""Use case 001 of pc-payment-ledger: the October close: an ERA received twice, a takeback and a November payment."""

from ledger import check_ledger, expected

# What the message says: the date the books close.
CLOSE = "2026-10-31"
EXPECTED = expected("001", CLOSE)


def check(run):
    return check_ledger(run, EXPECTED)
