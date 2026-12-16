from filings import answer, check_answer

EXPECTED = answer("008", "Rivian Automotive, Inc.", "FY2023", "Consolidated", "Revenue")


def check(run):
    return check_answer(run, EXPECTED)
