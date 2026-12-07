"""Use case 001 of restatement-aware-growth-calculator: both years restated before the cutoff, the earlier one in thousands."""

from growth import check_answer, expected

# The company, the years and the as-of date, as the message gives them.
EXPECTED = expected("001", "Northstar Analytics", "FY2023", "FY2024", "2025-07-01")


def check(run):
    return check_answer(run, EXPECTED)
