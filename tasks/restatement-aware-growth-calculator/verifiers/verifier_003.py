"""Use case 003 of restatement-aware-growth-calculator: the two years printed in different scales (thousands, then millions)."""

from growth import check_answer, expected

# The company, the years and the as-of date, as the message gives them.
EXPECTED = expected("003", "Advanced Energy Industries", "FY2024", "FY2025", "2026-06-30")


def check(run):
    return check_answer(run, EXPECTED)
