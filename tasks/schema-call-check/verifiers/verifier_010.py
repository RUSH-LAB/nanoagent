"""Use case 010 of schema-call-check: a coding agent's session whose string arguments hold JSON-looking text that is only a string."""

from calls import answer, check_answer

EXPECTED = answer("010")  # from the case's tools.json and calls.jsonl


def check(run):
    return check_answer(run, EXPECTED)
