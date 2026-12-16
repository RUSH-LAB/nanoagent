"""Use case 001 of pc-payment-ledger: last month's close: an ERA received twice, a takeback and a payment on the 1st."""

from ledger import check_ledger, expected
from rundate import day, today

# What the message says: the date the books close.
CLOSE = day("+0m-1d", today).isoformat()
EXPECTED = expected("001", CLOSE, today)


def check(run):
    return check_ledger(run, EXPECTED)
