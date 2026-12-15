from growth import check_answer, expected

EXPECTED = expected("007", "Fjordlight Marine", "FY2023", "FY2024", "2025-06-01")


def check(run):
    return check_answer(run, EXPECTED)
