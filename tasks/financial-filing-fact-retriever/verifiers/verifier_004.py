"""Use case 004 of financial-filing-fact-retriever: the net sales of Sealed Air's Food segment in FY2025, not the company's."""

from filings import answer, check_answer

# The fact the prompt asks for: company, period, scope and metric.
EXPECTED = answer("004", "Sealed Air Corporation", "FY2025", "Segment: Food", "Revenue")


def check(run):
    return check_answer(run, EXPECTED)
