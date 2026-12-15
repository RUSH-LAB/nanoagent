from memory import check_answer, expected

EXPECTED = expected("010", "aggressive", "NVDA", "bear", "2026-11-05T00:00:00Z", 60, 5)


def check(run):
    return check_answer(run, EXPECTED)
