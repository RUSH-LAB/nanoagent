"""Use case 002 of expense-settler: the student's group roommates."""

from settle import check as check_payments
from settle import owed, plan, sheet

OWED = owed(sheet("002"))
EXPECTED = plan(OWED)


def check(run):
    return check_payments(run, OWED)
