from daily import check_answer, expected

EXPECTED = expected("001", "2026-01-12", "2026-01-14")


def check(run):
    return check_answer(run, EXPECTED)
