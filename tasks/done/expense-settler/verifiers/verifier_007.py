"""Use case 007 of expense-settler: a cabin weekend whose two friend groups settle separately, which the biggest-debtor shortcut misses."""

from settle import check as check_payments
from settle import owed, plan, sheet

OWED = owed(sheet("007"))
EXPECTED = plan(OWED)


def check(run):
    return check_payments(run, OWED)
