"""Use case 004 of restatement-aware-growth-calculator: a base year with no revenue."""

from growth import check_answer, expected

# The company, the years and the as-of date, as the message gives them.
EXPECTED = expected("004", "Madrigal Pharmaceuticals", "FY2023", "FY2024", "2025-07-01")


def check(run):
    return check_answer(run, EXPECTED)
