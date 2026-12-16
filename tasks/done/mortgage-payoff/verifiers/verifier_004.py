"""Use case 004 of mortgage-payoff: a 0% loan."""

from payoff import answer, check_answer

# The loan as the prompt states it: balance and payments in cents, the annual rate in basis points.
EXPECTED = answer(balance_cents=1234567, rate_bps=0, payment_cents=50000, extra_cents=10000)


def check(run):
    return check_answer(run, EXPECTED)
