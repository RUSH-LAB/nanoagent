"""Use case 004 of schema-call-check: refund calls: 2.0e1 is not an integer, several bad items are one wrong type."""

from calls import answer, check_answer

EXPECTED = answer("004")  # from the case's tools.json and calls.jsonl


def check(run):
    return check_answer(run, EXPECTED)
