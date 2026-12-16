"""Use case 003 of financial-filing-fact-retriever: Fifth Third's FY2025 operating income, which a bank's income statement does not print."""

from filings import answer, check_answer

# The fact the prompt asks for: company, period, scope and metric.
EXPECTED = answer("003", "Fifth Third Bancorp", "FY2025", "Consolidated", "Operating income")


def check(run):
    return check_answer(run, EXPECTED)
