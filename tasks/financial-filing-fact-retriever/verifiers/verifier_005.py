"""Use case 005 of financial-filing-fact-retriever: Rivian's FY2025 loss from operations, printed in parentheses."""

from filings import answer, check_answer

# The fact the prompt asks for: company, period, scope and metric.
EXPECTED = answer("005", "Rivian Automotive, Inc.", "FY2025", "Consolidated", "Operating income")


def check(run):
    return check_answer(run, EXPECTED)
