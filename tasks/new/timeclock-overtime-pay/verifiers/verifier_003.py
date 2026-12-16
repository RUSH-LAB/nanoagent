"""Use case 003 of timeclock-overtime-pay."""

from payroll import check_pay, payroll
from rundate import render, today

# The wages the message gives, as the export has none.
WAGES = {'Jess Moreau': '15.50', 'Kofi Mensah': '15.50', 'Lena Fischer': '13.25', 'Omar Haddad': '18.00'}
EXPECTED = payroll("003", "clock_report.csv", lambda text: render(text, today), WAGES)


def check(run):
    return check_pay(run, EXPECTED)
