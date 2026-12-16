"""Use case 009 of timeclock-overtime-pay."""

from payroll import check_pay, payroll
from rundate import render, today

EXPECTED = payroll("009", "nursing_punches.csv", lambda text: render(text, today))


def check(run):
    return check_pay(run, EXPECTED)
