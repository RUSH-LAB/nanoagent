"""Use case 001 of mortgage-payoff: a typical extra payment."""

from payoff import answer, check_answer

# The loan as the prompt states it: balance and payments in cents, the annual rate in basis points.
EXPECTED = answer(balance_cents=20000000, rate_bps=550, payment_cents=150000, extra_cents=25000)


def check(run):
    return check_answer(run, EXPECTED)
