"""Use case 008 of expense-settler: a camping trip told in a message, with a double share, a treat and a refund."""

from settle import check as check_payments
from settle import expense, owed, plan

# The expenses the message tells: who paid, the amount, and who shares it.
EXPENSES = [expense(*row) for row in [('Owen', '84.00', 'Owen, Jess, Priya, Dev'), ('Owen', '-12.00', 'Owen, Jess, Priya, Dev'), ('Jess', '52.60', 'Owen, Jess x2, Priya, Dev'), ('Priya', '30.00', 'Jess, Dev, Owen'), ('Dev', '27.40', 'Dev, Priya')]]
OWED = owed(EXPENSES)
EXPECTED = plan(OWED)


def check(run):
    return check_payments(run, OWED)
