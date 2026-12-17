"""Use case 006 of debt-payoff-plan: minimums only, with one loan's minimum below its interest, so never."""

from debts import check_answer, plan, read_debts

# The list's own column headings for name, balance, APR and minimum, and the monthly amount the prompt states.
EXPECTED = plan(read_debts("006/loans.csv", "Loan", "Principal balance", "Interest rate", "Monthly minimum"), 40300)


def check(run):
    return check_answer(run, EXPECTED)
