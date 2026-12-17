"""Use case 005 of debt-payoff-plan: two cards at the same APR, the smaller balance ranked first, and a 0% family loan."""

from debts import check_answer, plan, read_debts

# The list's own column headings for name, balance, APR and minimum, and the monthly amount the prompt states.
EXPECTED = plan(read_debts("005/cards.csv", "Debt", "Balance", "APR", "Minimum"), 60000)


def check(run):
    return check_answer(run, EXPECTED)
