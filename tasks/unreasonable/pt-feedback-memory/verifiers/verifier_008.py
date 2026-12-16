from memory import check_answer, expected

EXPECTED = expected("008", "growth", "AAPL", "bull", "2026-09-30T20:00:00Z", 120, 6)


def check(run):
    return check_answer(run, EXPECTED)
