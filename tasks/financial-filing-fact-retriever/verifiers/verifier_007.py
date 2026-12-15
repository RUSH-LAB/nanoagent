from filings import answer, check_answer

EXPECTED = answer("007", "Sealed Air Corporation", "FY2025 Q2", "Segment: Protective", "Revenue")


def check(run):
    return check_answer(run, EXPECTED)
