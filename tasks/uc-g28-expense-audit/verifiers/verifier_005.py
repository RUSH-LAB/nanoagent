"""Use case 005 of uc-g28-expense-audit: the lines not paid in full and the corrected total."""

from audit import answer, check_answer

# The trip's departure and return (local) and the combined federal per diem the prompt states.
EXPECTED = answer(('005', 'expense_report_TR-26-1103.csv', '2026-11-03T09:00', '2026-11-04T08:59', 201.0)[0], 'expense_report_TR-26-1103.csv', '2026-11-03T09:00', '2026-11-04T08:59', 201.0)


def check(run):
    return check_answer(run, EXPECTED)
