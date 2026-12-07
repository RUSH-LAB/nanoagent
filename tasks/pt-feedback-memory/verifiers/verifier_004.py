"""Use case 004 of pt-feedback-memory: a 60-day TTL, an unresolved memory and an expired one."""

from memory import check_answer, expected

# The query, as the message gives it.
EXPECTED = expected("004", "conservative", "TLT", "bear", "2026-12-01T21:00:00Z", 60, 3)


def check(run):
    return check_answer(run, EXPECTED)
