"""Use case 005 of schema-call-check: smart home calls: a wrong-type enum value is the wrong type only."""

from calls import answer, check_answer

EXPECTED = answer("005")  # from the case's tools.json and calls.jsonl


def check(run):
    return check_answer(run, EXPECTED)
