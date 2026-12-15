from daily import check_answer, expected

EXPECTED = expected("009", "2024-02-28", "2024-03-01")


def check(run):
    return check_answer(run, EXPECTED)
