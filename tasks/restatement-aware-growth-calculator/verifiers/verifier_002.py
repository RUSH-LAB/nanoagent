"""Use case 002 of restatement-aware-growth-calculator: a cutoff after one restatement and before the other."""

from growth import check_answer, expected

# The company, the years and the as-of date, as the message gives them.
EXPECTED = expected("002", "Pellham Logistics", "FY2023", "FY2024", "2025-03-01")


def check(run):
    return check_answer(run, EXPECTED)
