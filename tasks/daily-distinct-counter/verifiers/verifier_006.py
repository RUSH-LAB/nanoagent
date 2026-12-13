from daily import check_answer, expected

EXPECTED = expected("006", "2026-06-08", "2026-06-09")


def check(run):
    return check_answer(run, EXPECTED)
