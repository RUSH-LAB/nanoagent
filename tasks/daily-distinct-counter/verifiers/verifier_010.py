from daily import check_answer, expected

EXPECTED = expected("010", "2025-09-27", "2025-10-03")


def check(run):
    return check_answer(run, EXPECTED)
