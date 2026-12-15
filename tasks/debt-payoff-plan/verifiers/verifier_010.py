"""Use case 010 of debt-payoff-plan: two small cards paid off in the same month, listed in rank order."""

from debts import check_answer, plan, read_debts

# The list's own column headings for name, balance, APR and minimum, and the monthly amount the prompt states.
EXPECTED = plan(read_debts("010/leftover balances.csv", "Debt", "Balance", "APR", "Minimum"), 40000)


def check(run):
    return check_answer(run, EXPECTED)
