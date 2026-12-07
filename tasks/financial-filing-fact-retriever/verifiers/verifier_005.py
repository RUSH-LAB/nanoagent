"""Use case 005 of financial-filing-fact-retriever: Fjordline's FY2025 operating loss, printed in parentheses."""

from filings import answer, check_answer

# The fact the prompt asks for: company, period, scope and metric.
EXPECTED = answer("005", "Fjordline Shipping", "FY2025", "Consolidated", "Operating income")


def check(run):
    return check_answer(run, EXPECTED)
