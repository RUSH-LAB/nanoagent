"""Use case 002 of uc-g28-expense-audit: the lines not paid in full and the corrected total."""

from audit import answer, check_answer

# The trip's departure and return (local) and the combined federal per diem the prompt states.
EXPECTED = answer(('002', 'expense_report_TR-26-0818.csv', '2026-08-18T21:30', '2026-08-21T19:45', 395.0)[0], 'expense_report_TR-26-0818.csv', '2026-08-18T21:30', '2026-08-21T19:45', 395.0)


def check(run):
    return check_answer(run, EXPECTED)
