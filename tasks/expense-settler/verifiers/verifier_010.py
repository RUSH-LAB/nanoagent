"""Use case 010 of expense-settler: two families and a friend at a lake house, the families taking three and two shares."""

from settle import check as check_payments
from settle import owed, plan, sheet

OWED = owed(sheet("010"))
EXPECTED = plan(OWED)


def check(run):
    return check_payments(run, OWED)
