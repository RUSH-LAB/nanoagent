"""Use case 003 of uc-g28-expense-audit: the lines not paid in full and the corrected total."""

from audit import answer, check_answer

# The trip's departure and return (local) and the combined federal per diem the prompt states.
EXPECTED = answer(('003', 'expense_report_TR-26-0928.csv', '2026-09-28T08:20', '2026-10-01T18:05', 398.0)[0], 'expense_report_TR-26-0928.csv', '2026-09-28T08:20', '2026-10-01T18:05', 398.0)


def check(run):
    return check_answer(run, EXPECTED)
