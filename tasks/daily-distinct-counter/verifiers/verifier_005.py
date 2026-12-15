from daily import check_answer, expected

EXPECTED = expected("005", "2026-05-15", "2026-05-17")


def check(run):
    return check_answer(run, EXPECTED)
