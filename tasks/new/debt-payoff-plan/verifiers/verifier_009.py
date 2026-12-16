"""Use case 009 of debt-payoff-plan: a budget tab with its columns in another order and an extra column."""

from debts import check_answer, plan, read_debts

# The list's own column headings for name, balance, APR and minimum, and the monthly amount the prompt states.
EXPECTED = plan(read_debts("009/Budget 2026 - Debts.csv", "Account", "Balance owed", "Rate (APR %)", "Min payment"), 75000)


def check(run):
    return check_answer(run, EXPECTED)
