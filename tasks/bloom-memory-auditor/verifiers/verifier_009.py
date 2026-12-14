"""Use case 009 of bloom-memory-auditor: a tiny saturated filter, 64 bits and 2 hashes: many false positives and no false negative, so not corrupted."""

from audit import audit, check_answer

EXPECTED = audit("009")


def check(run):
    return check_answer(run, EXPECTED)
