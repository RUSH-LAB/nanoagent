"""Use case 007 of timeclock-overtime-pay."""

from payroll import check_pay, payroll
from rundate import render, today

EXPECTED = payroll("007", "rec_center_hours.csv", lambda text: render(text, today))


def check(run):
    return check_pay(run, EXPECTED)
