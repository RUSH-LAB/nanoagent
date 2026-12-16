from growth import check_answer, expected

EXPECTED = expected("008", "Mistral Royalties", "FY2023", "FY2024", "2025-03-31")


def check(run):
    return check_answer(run, EXPECTED)
