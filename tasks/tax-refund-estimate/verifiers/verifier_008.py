"""Use case 008 of tax-refund-estimate: wages below the standard deduction, so no tax and all withholding back."""

from tax import check_answer, estimate

# The facts as the prompt states them, money in cents (anything it doesn't mention is zero).
EXPECTED = estimate(status="single", wages=1420000, withheld=38000)


def check(run):
    return check_answer(run, EXPECTED)
