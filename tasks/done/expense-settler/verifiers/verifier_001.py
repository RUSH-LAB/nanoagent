"""Use case 001 of expense-settler: the student's group trip."""

from settle import check as check_payments
from settle import owed, plan, sheet

OWED = owed(sheet("001"))
EXPECTED = plan(OWED)


def check(run):
    return check_payments(run, OWED)
