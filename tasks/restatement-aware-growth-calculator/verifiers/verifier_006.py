from growth import check_answer, expected

EXPECTED = expected("006", "Kestrel Wharf", "FY2023", "FY2024", "2025-04-30")


def check(run):
    return check_answer(run, EXPECTED)
