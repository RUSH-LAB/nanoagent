"""Use case 005 of mortgage-payoff: a payment a few cents above the interest, which takes over 100 years."""

from payoff import answer, check_answer

# The loan as the prompt states it: balance and payments in cents, the annual rate in basis points.
EXPECTED = answer(balance_cents=50000000, rate_bps=700, payment_cents=291700, extra_cents=5000)


def check(run):
    return check_answer(run, EXPECTED)
