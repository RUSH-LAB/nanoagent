from daily import check_answer, expected

EXPECTED = expected("002", "2025-12-31", "2026-01-01")


def check(run):
    return check_answer(run, EXPECTED)
