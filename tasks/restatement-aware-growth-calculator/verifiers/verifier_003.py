"""Use case 003 of restatement-aware-growth-calculator: one year in millions and the other in thousands, revenue falling."""

from growth import check_answer, expected

# The company, the years and the as-of date, as the message gives them.
EXPECTED = expected("003", "Harbor Textiles", "FY2023", "FY2024", "2025-07-01")


def check(run):
    return check_answer(run, EXPECTED)
