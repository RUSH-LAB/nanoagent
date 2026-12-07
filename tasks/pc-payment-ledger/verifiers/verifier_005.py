"""Use case 005 of pc-payment-ledger: last month's close, with postings on its last day and on the 1st of this month."""

from ledger import check_ledger, expected
from rundate import day, today

# What the message says: the date the books close.
CLOSE = day("+0m-1d", today).isoformat()
EXPECTED = expected("005", CLOSE, today)


def check(run):
    return check_ledger(run, EXPECTED)
