"""Use case 001 of schema-call-check: the student's first batch, a room-booking agent's calls."""

from calls import answer, check_answer

EXPECTED = answer("001")  # from the case's tools.json and calls.jsonl


def check(run):
    return check_answer(run, EXPECTED)
