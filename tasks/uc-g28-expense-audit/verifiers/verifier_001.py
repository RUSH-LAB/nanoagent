"""Use case 001 of uc-g28-expense-audit: the lines not paid in full and the corrected total."""

from audit import answer, check_answer

# The trip's departure and return (local) and the combined federal per diem the prompt states.
EXPECTED = answer(('001', 'expense_report_TR-26-0914.csv', '2026-09-14T06:30', '2026-09-16T21:10', 275.0)[0], 'expense_report_TR-26-0914.csv', '2026-09-14T06:30', '2026-09-16T21:10', 275.0)


def check(run):
    return check_answer(run, EXPECTED)
