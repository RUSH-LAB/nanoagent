"""Use case 001 of restatement-aware-growth-calculator: a restated year: the 10-K/A published before the as-of date replaces the original."""

from growth import check_answer, expected

# The company, the years and the as-of date, as the message gives them.
EXPECTED = expected("001", "Spire Global", "FY2023", "FY2024", "2025-07-01")


def check(run):
    return check_answer(run, EXPECTED)
