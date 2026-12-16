"""Use case 006 of expense-settler: three roommates who are already even, once the leftover cents go to the right people."""

from settle import check as check_payments
from settle import owed, plan, sheet

OWED = owed(sheet("006"))
EXPECTED = plan(OWED)


def check(run):
    return check_payments(run, OWED)
