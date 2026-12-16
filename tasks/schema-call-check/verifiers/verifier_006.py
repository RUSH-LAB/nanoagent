"""Use case 006 of schema-call-check: a shopping assistant's whole session, mostly valid, with prices, quantities and postal codes of the wrong JSON type."""

from calls import answer, check_answer

EXPECTED = answer("006")  # from the case's tools.json and calls.jsonl


def check(run):
    return check_answer(run, EXPECTED)
