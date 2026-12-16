"""Use case 001 of debt-payoff-plan: three debts and no method named, so the avalanche."""

from debts import check_answer, plan, read_debts

# The list's own column headings for name, balance, APR and minimum, and the monthly amount the prompt states.
EXPECTED = plan(read_debts("001/Debts - Sheet1.csv", "Debt", "Balance", "APR", "Min Payment"), 90000)


def check(run):
    return check_answer(run, EXPECTED)
