from growth import check_answer, expected

EXPECTED = expected("009", "Bracken Devices", "FY2023", "FY2024", "2025-05-15")


def check(run):
    return check_answer(run, EXPECTED)
