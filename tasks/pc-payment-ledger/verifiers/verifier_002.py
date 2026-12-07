"""Use case 002 of pc-payment-ledger: last month's close: a claim paid twice, and a claim with nothing posted."""

from ledger import check_ledger, expected
from rundate import day, today

# What the message says: the date the books close.
CLOSE = day("+0m-1d", today).isoformat()
EXPECTED = expected("002", CLOSE, today)


def check(run):
    return check_ledger(run, EXPECTED)
