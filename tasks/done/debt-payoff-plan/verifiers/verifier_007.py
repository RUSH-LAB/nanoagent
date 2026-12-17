"""Use case 007 of debt-payoff-plan: the snowball over a student card and four federal loans, two of them the same
balance, so the higher APR goes first."""

from debts import check_answer, plan, read_debts

# The list's own column headings for name, balance, APR and minimum, and the monthly amount the prompt states.
EXPECTED = plan(read_debts("007/my loans.csv", "Loan", "Balance", "Interest rate", "Monthly payment"), 50000, "snowball")


def check(run):
    return check_answer(run, EXPECTED)
