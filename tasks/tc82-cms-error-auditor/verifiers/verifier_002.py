"""Use case 002 of tc82-cms-error-auditor: the Bay Area sketch, whose build skipped a shard after a crash, so some estimates fall under the exact counts."""

from cms import audit, check_answer

EXPECTED = audit("002")


def check(run):
    return check_answer(run, EXPECTED)
