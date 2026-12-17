"""Use case 007 of debt-payoff-plan: one car loan paid above its minimum."""

from debts import check_answer, plan, read_debts

# The list's own column headings for name, balance, APR and minimum, and the monthly amount the prompt states.
EXPECTED = plan(read_debts("007/car.csv", "Debt", "Balance", "APR", "Payment"), 70000)


def check(run):
    return check_answer(run, EXPECTED)
