"""Use case 004 of tax-refund-estimate: qualified dividends and a long-term gain taxed at 15%, with no withholding on them, so tax is owed."""

from tax import check_answer, estimate

# The facts as the prompt states them, money in cents (anything it doesn't mention is zero).
EXPECTED = estimate(status="single", wages=7200000, withheld=780000, ordinary_dividends=340000, qualified_dividends=290000, long_term=850000)


def check(run):
    return check_answer(run, EXPECTED)
