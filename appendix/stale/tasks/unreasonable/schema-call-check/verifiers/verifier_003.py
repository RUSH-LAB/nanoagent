"""Use case 003 of schema-call-check: a calendar assistant's calls: a required parameter given as null is the wrong type, not missing."""

from calls import answer, check_answer

EXPECTED = answer("003")  # from the case's tools.json and calls.jsonl


def check(run):
    return check_answer(run, EXPECTED)
