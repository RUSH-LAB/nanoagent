"""Use case 007 of schema-call-check: a cloud agent's calls to PascalCase tools, often written in camelCase, so violations sort uppercase first."""

from calls import answer, check_answer

EXPECTED = answer("007")  # from the case's tools.json and calls.jsonl


def check(run):
    return check_answer(run, EXPECTED)
