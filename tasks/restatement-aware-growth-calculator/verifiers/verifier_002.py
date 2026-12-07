"""Use case 002 of restatement-aware-growth-calculator: a cutoff before the restatement was published, so the originals stand."""

from growth import check_answer, expected

# The company, the years and the as-of date, as the message gives them.
EXPECTED = expected("002", "Stran & Company", "FY2022", "FY2023", "2024-12-31")


def check(run):
    return check_answer(run, EXPECTED)
