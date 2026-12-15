from daily import check_answer, expected

EXPECTED = expected("003", "2026-03-03", "2026-03-04")


def check(run):
    return check_answer(run, EXPECTED)
