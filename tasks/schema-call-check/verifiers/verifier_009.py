"""Use case 009 of schema-call-check: a travel agent's calls: null against missing, integer enums written 1.0 or true, and enum case and spaces."""

from calls import answer, check_answer

EXPECTED = answer("009")  # from the case's tools.json and calls.jsonl


def check(run):
    return check_answer(run, EXPECTED)
