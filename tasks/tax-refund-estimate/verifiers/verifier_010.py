"""Use case 010 of tax-refund-estimate: investment income mostly inside the 0% bracket."""

from tax import check_answer, estimate

# The facts as the prompt states them, money in cents (anything it doesn't mention is zero).
EXPECTED = estimate(status="single", wages=3000000, withheld=110000, ordinary_dividends=1250000, qualified_dividends=1200000, long_term=900000)


def check(run):
    return check_answer(run, EXPECTED)
