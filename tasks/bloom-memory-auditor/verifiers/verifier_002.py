"""Use case 002 of bloom-memory-auditor: a sound filter with false positives the log skipped, over frontier.txt."""

from audit import audit, check_answer

EXPECTED = audit("002")


def check(run):
    return check_answer(run, EXPECTED)
