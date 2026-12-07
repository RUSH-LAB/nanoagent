"""Use case 005 of restatement-aware-growth-calculator: growth of exactly 1.245 percent, rounded half up."""

from growth import check_answer, expected

# The company, the years and the as-of date, as the message gives them.
EXPECTED = expected("005", "Cobalt Foods", "FY2023", "FY2024", "2025-07-01")


def check(run):
    return check_answer(run, EXPECTED)
