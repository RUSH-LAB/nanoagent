"""Use case 006 of timeclock-overtime-pay."""

from payroll import check_pay, payroll
from rundate import render, today

EXPECTED = payroll("006", "guard_shifts.csv", lambda text: render(text, today))


def check(run):
    return check_pay(run, EXPECTED)
