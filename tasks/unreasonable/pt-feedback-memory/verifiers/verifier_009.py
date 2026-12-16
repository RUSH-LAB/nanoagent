from memory import check_answer, expected

EXPECTED = expected("009", "conservative", "MSFT", "bull", "2026-09-15T15:00:00Z", 100, 1)


def check(run):
    return check_answer(run, EXPECTED)
