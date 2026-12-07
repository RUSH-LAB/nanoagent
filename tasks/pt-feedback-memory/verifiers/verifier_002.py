"""Use case 002 of pt-feedback-memory: the same store asked for income, KO, bear: a negative utility."""

from memory import check_answer, expected

# The query, as the message gives it.
EXPECTED = expected("002", "income", "KO", "bear", "2026-10-05T21:00:00Z", 30, 4)


def check(run):
    return check_answer(run, EXPECTED)
