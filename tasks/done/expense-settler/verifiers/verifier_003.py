"""Use case 003 of expense-settler: the student's group refund."""

from settle import check as check_payments
from settle import owed, plan, sheet

OWED = owed(sheet("003"))
EXPECTED = plan(OWED)


def check(run):
    return check_payments(run, OWED)
