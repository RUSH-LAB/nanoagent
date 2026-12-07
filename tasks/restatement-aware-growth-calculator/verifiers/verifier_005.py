"""Use case 005 of restatement-aware-growth-calculator: growth of exactly 69.325%."""

from growth import check_answer, expected

# The company, the years and the as-of date, as the message gives them.
EXPECTED = expected("005", "Hims & Hers Health", "FY2023", "FY2024", "2025-07-01")


def check(run):
    return check_answer(run, EXPECTED)
