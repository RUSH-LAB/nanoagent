"""Use case 004 of financial-filing-fact-retriever: the revenue of Blue Harbor's Frozen Foods segment in FY2024, not the company's."""

from filings import answer, check_answer

# The fact the prompt asks for: company, period, scope and metric.
EXPECTED = answer("004", "Blue Harbor Foods", "FY2024", "Segment: Frozen Foods", "Revenue")


def check(run):
    return check_answer(run, EXPECTED)
