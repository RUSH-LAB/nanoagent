"""Use case 002 of financial-filing-fact-retriever: Aster Vale's revenue for the second quarter of FY2025, not the year."""

from filings import answer, check_answer

# The fact the prompt asks for: company, period, scope and metric.
EXPECTED = answer("002", "Aster Vale Robotics", "FY2025 Q2", "Consolidated", "Revenue")


def check(run):
    return check_answer(run, EXPECTED)
