from daily import check_answer, expected

EXPECTED = expected("008", "2025-08-10", "2025-08-12")


def check(run):
    return check_answer(run, EXPECTED)
