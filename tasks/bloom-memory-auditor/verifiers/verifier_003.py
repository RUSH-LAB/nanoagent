"""Use case 003 of bloom-memory-auditor: a filter that agrees with the log on every frontier action."""

from audit import audit, check_answer

EXPECTED = audit("003")


def check(run):
    return check_answer(run, EXPECTED)
