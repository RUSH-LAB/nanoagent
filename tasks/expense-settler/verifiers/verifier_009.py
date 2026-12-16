"""Use case 009 of expense-settler: a bachelorette weekend with refunds, a double share and costs the bride doesn't share."""

from settle import check as check_payments
from settle import owed, plan, sheet

OWED = owed(sheet("009"))
EXPECTED = plan(OWED)


def check(run):
    return check_payments(run, OWED)
