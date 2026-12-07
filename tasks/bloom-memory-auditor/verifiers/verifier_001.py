"""Use case 001 of bloom-memory-auditor: a filter that lost bits, checked over frontier.txt."""

from audit import audit, check_answer

EXPECTED = audit("001")


def check(run):
    return check_answer(run, EXPECTED)
