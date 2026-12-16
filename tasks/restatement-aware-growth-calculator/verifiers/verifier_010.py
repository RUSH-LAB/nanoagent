from growth import check_answer, expected

EXPECTED = expected("010", "Plover Instruments", "FY2023", "FY2024", "2025-02-27")


def check(run):
    return check_answer(run, EXPECTED)
