from memory import check_answer, expected

EXPECTED = expected("007", "income", "TLT", "bear", "2026-11-25T21:00:00Z", 21, 2)


def check(run):
    return check_answer(run, EXPECTED)
