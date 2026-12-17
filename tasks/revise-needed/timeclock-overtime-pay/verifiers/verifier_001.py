"""Use case 001 of timeclock-overtime-pay."""

from payroll import check_pay, payroll
from rundate import render, today

EXPECTED = payroll("001", "timeclock_export.csv", lambda text: render(text, today))


def check(run):
    return check_pay(run, EXPECTED)
