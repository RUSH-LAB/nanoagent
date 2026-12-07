"""Use case 004 of financial-filing-fact-retriever: the revenue of Elmstead's Flexible Films segment in FY2025, not the company's."""

from filings import answer, check_answer

# The fact the prompt asks for: company, period, scope and metric.
EXPECTED = answer("004", "Elmstead Packaging", "FY2025", "Segment: Flexible Films", "Revenue")


def check(run):
    return check_answer(run, EXPECTED)
