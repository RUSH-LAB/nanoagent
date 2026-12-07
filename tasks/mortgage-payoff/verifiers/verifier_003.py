"""Use case 003 of mortgage-payoff: a payment that only covers the interest, which the extra makes amortize."""

from payoff import answer, check_answer

# The loan as the prompt states it: balance and payments in cents, the annual rate in basis points.
EXPECTED = answer(balance_cents=30000000, rate_bps=600, payment_cents=150000, extra_cents=20000)


def check(run):
    return check_answer(run, EXPECTED)
