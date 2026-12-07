"""Use case 005 of expense-settler: the student's group dinner."""

from settle import check as check_payments
from settle import owed, plan, expense

# The expenses the message tells: who paid, the amount, and who shares it.
EXPENSES = [expense(*row) for row in [('Rosa', '64.00', 'Malik, Pete'), ('Malik', '27.00', 'Rosa, Malik, Pete'), ('Pete', '15.00', 'Rosa, Pete'), ('Malik', '18.50', 'Malik, Pete')]]
OWED = owed(EXPENSES)
EXPECTED = plan(OWED)


def check(run):
    return check_payments(run, OWED)
