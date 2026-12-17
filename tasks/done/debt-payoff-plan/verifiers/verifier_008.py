"""Use case 008 of debt-payoff-plan: the snowball asked for in plain words, its first target a 0% medical bill."""

from debts import check_answer, plan, read_debts

# The list's own column headings for name, balance, APR and minimum, and the monthly amount the prompt states.
EXPECTED = plan(read_debts("008/Payoff plan.csv", "Creditor", "Current balance", "APR", "Min"), 110000, "snowball")


def check(run):
    return check_answer(run, EXPECTED)
