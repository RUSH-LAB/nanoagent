"""Use case 003 of pc-payment-ledger: last month's close, with a takeback posted on the 1st of this month."""

from ledger import check_ledger, expected
from rundate import day, today

# What the message says: the date the books close.
CLOSE = day("+0m-1d", today).isoformat()
EXPECTED = expected("003", CLOSE, today)


def check(run):
    return check_ledger(run, EXPECTED)
