"""Use case 005 of financial-filing-fact-retriever: Aster Vale's FY2024 operating loss, printed in parentheses."""

from filings import answer, check_answer

# The fact the prompt asks for: company, period, scope and metric.
EXPECTED = answer("005", "Aster Vale Robotics", "FY2024", "Consolidated", "Operating income")


def check(run):
    return check_answer(run, EXPECTED)
