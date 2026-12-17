"""Use case 007 of tax-refund-estimate: state and local taxes above the $40,000 cap."""

from tax import check_answer, estimate

# The facts as the prompt states them, money in cents (anything it doesn't mention is zero).
EXPECTED = estimate(status="joint", wages=23600000, withheld=3720000, interest=150000, mortgage_interest=620000, state_local_taxes=4610000)


def check(run):
    return check_answer(run, EXPECTED)
