"""Use case 003 of debt-payoff-plan: a monthly amount below the minimums, so not possible."""

from debts import check_answer, plan, read_debts

# The list's own column headings for name, balance, APR and minimum, and the monthly amount the prompt states.
EXPECTED = plan(read_debts("003/what we owe.csv", "Card", "Balance", "Rate", "Min due"), 45000)


def check(run):
    return check_answer(run, EXPECTED)
