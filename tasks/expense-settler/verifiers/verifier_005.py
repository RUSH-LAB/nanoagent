"""Use case 005 of expense-settler: the student's group dinner."""

from settle import check as check_payments
from settle import owed, plan, expense

# The expenses the message tells: who paid, the amount, and who shares it.
EXPENSES = [expense(*row) for row in [('Eva', '64.00', 'Finn, Gus'), ('Finn', '27.00', 'Eva, Finn, Gus'), ('Gus', '15.00', 'Eva, Gus'), ('Finn', '18.50', 'Finn, Gus')]]
OWED = owed(EXPENSES)
EXPECTED = plan(OWED)


def check(run):
    return check_payments(run, OWED)
