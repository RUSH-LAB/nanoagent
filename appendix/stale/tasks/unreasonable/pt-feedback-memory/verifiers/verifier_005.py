"""Use case 005 of pt-feedback-memory: four memories tied on score, two of them tied on everything but their id."""

from memory import check_answer, expected

# The query, as the message gives it.
EXPECTED = expected("005", "growth", "AAPL", "bull", "2026-06-15T20:00:00Z", 14, 4)


def check(run):
    return check_answer(run, EXPECTED)
