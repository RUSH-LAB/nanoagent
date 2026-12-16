"""Use case 001 of pt-feedback-memory: growth, NVDA, bull: a tie on utility broken by resolution time, an unresolved and a not-yet-resolved memory."""

from memory import check_answer, expected

# The query, as the message gives it.
EXPECTED = expected("001", "growth", "NVDA", "bull", "2026-10-05T21:00:00Z", 30, 5)


def check(run):
    return check_answer(run, EXPECTED)
