"""Use case 004 of expense-settler: the student's group club."""

from settle import check as check_payments
from settle import owed, plan, sheet

OWED = owed(sheet("004"))
EXPECTED = plan(OWED)


def check(run):
    return check_payments(run, OWED)
