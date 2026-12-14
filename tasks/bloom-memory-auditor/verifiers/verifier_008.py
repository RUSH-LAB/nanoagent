"""Use case 008 of bloom-memory-auditor: actions skipped but never tried are false positives, and one action that failed when tried reads as untried."""

from audit import audit, check_answer

EXPECTED = audit("008")


def check(run):
    return check_answer(run, EXPECTED)
