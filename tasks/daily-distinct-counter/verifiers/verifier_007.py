from daily import check_answer, expected

EXPECTED = expected("007", "2025-11-01", "2025-11-03")


def check(run):
    return check_answer(run, EXPECTED)
