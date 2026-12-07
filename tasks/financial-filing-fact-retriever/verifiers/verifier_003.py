"""Use case 003 of financial-filing-fact-retriever: Cinder Peak's FY2025 operating income, which its report does not print."""

from filings import answer, check_answer

# The fact the prompt asks for: company, period, scope and metric.
EXPECTED = answer("003", "Cinder Peak Energy", "FY2025", "Consolidated", "Operating income")


def check(run):
    return check_answer(run, EXPECTED)
