"""Use case 004 of debt-payoff-plan: a tracker with a paid-off card and a totals row, both left out."""

from debts import check_answer, plan, read_debts

# The list's own column headings for name, balance, APR and minimum, and the monthly amount the prompt states.
EXPECTED = plan(read_debts("004/Debt tracker.csv", "Name", "Balance", "APR", "Minimum payment"), 85000)


def check(run):
    return check_answer(run, EXPECTED)
