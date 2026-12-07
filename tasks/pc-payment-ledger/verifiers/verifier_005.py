"""Use case 005 of pc-payment-ledger: the August close, with postings on the 31st and on 1 September."""

from ledger import check_ledger, expected

# What the message says: the date the books close.
CLOSE = "2026-08-31"
EXPECTED = expected("005", CLOSE)


def check(run):
    return check_ledger(run, EXPECTED)
