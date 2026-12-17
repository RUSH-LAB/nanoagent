"""Use case 006 of tax-refund-estimate: a joint return whose itemized deductions beat the standard deduction."""

from tax import check_answer, estimate

# The facts as the prompt states them, money in cents (anything it doesn't mention is zero).
EXPECTED = estimate(status="joint", wages=19800000, withheld=2450000, children=1, mortgage_interest=1840000, charity=310000, state_local_taxes=2380000)


def check(run):
    return check_answer(run, EXPECTED)
