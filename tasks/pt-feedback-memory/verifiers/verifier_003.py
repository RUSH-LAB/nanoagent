"""Use case 003 of pt-feedback-memory: memories resolved exactly at the TTL, one second past it, at the cutoff and one second after."""

from memory import check_answer, expected

# The query, as the message gives it.
EXPECTED = expected("003", "balanced", "SPY", "bear", "2026-12-04T21:00:00Z", 30, 10)


def check(run):
    return check_answer(run, EXPECTED)
