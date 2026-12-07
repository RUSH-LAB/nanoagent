"""Use case 001 of financial-filing-fact-retriever: Blue Harbor's total assets at the end of FY2025, printed in thousands."""

from filings import answer, check_answer

# The fact the prompt asks for: company, period, scope and metric.
EXPECTED = answer("001", "Blue Harbor Foods", "FY2025", "Consolidated", "Total assets")


def check(run):
    return check_answer(run, EXPECTED)
