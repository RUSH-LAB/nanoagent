"""Use case 004 of uc-g28-expense-audit: the lines not paid in full and the corrected total."""

from audit import answer, check_answer

# The trip's departure and return (local) and the combined federal per diem the prompt states.
EXPECTED = answer(('004', 'expense_report_TR-26-0706B.csv', '2026-07-06T08:00', '2026-08-05T07:59', 189.0)[0], 'expense_report_TR-26-0706B.csv', '2026-07-06T08:00', '2026-08-05T07:59', 189.0)


def check(run):
    return check_answer(run, EXPECTED)
