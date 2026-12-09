"""Use case 008 of schema-call-check: an analytics agent's array parameters: nested, mixed, object or null items, each bad array one WRONG_TYPE."""

from calls import answer, check_answer

EXPECTED = answer("008")  # from the case's tools.json and calls.jsonl


def check(run):
    return check_answer(run, EXPECTED)
