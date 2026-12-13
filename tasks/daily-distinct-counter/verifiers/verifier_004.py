from daily import check_answer, expected

EXPECTED = expected("004", "2026-04-06", "2026-04-09")


def check(run):
    return check_answer(run, EXPECTED)
