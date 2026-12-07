"""Use case 002 of mortgage-payoff: no extra payment, so the plan is the baseline."""

from payoff import answer, check_answer

# The loan as the prompt states it: balance and payments in cents, the annual rate in basis points.
EXPECTED = answer(balance_cents=31250000, rate_bps=425, payment_cents=160000, extra_cents=0)


def check(run):
    return check_answer(run, EXPECTED)
