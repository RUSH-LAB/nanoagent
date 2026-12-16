from memory import check_answer, expected

EXPECTED = expected("006", "balanced", "SPY", "bear", "2026-12-04T21:00:00Z", 90, 8)


def check(run):
    return check_answer(run, EXPECTED)
