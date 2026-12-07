"""Use case 002 of schema-call-check: a support bot's calls: exponents are not integers, several bad items are one wrong type."""

from calls import answer, check_answer

EXPECTED = answer("002")  # from the case's tools.json and calls.jsonl


def check(run):
    return check_answer(run, EXPECTED)
