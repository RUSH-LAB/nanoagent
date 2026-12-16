from filings import answer, check_answer

EXPECTED = answer("006", "Freshpet, Inc.", "FY2024 Q2", "Consolidated", "Operating income")


def check(run):
    return check_answer(run, EXPECTED)
