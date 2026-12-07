"""Use case 005 of bloom-memory-auditor: one false positive and one false negative, from a forwarded message."""

from audit import audit, check_answer

EXPECTED = audit("005")


def check(run):
    return check_answer(run, EXPECTED)
