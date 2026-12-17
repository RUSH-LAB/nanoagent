"""Use case 002 of debt-payoff-plan: the snowball, asked for by name."""

from debts import check_answer, plan, read_debts

# The list's own column headings for name, balance, APR and minimum, and the monthly amount the prompt states.
EXPECTED = plan(read_debts("002/debt snowball.csv", "Account", "Owed", "Interest Rate", "Minimum"), 70000, "snowball")


def check(run):
    return check_answer(run, EXPECTED)
