"""Use case 010 of bloom-memory-auditor: the filter code salts every key with the run profile, and the frontier repeats some keys."""

from audit import audit, check_answer

EXPECTED = audit("010")


def check(run):
    return check_answer(run, EXPECTED)
