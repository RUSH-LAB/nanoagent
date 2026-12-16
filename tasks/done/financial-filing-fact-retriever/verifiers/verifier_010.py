from filings import answer, check_answer

EXPECTED = answer("010", "Lindeveld Logistics NV", "FY2024", "Consolidated", "Total assets")


def check(run):
    return check_answer(run, EXPECTED)
