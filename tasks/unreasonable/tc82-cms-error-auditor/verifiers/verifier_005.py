"""Use case 005 of tc82-cms-error-auditor: the Atlanta pilot, queried with an old term list, so several rows are stale under the current normalization."""

from cms import audit, check_answer

EXPECTED = audit("005")


def check(run):
    return check_answer(run, EXPECTED)
