from filings import answer, check_answer

EXPECTED = answer("009", "Sealed Air Corporation", "FY2024", "Segment: Food", "Operating income")


def check(run):
    return check_answer(run, EXPECTED)
