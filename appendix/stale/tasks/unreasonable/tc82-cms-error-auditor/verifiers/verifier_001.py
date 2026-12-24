"""Use case 001 of tc82-cms-error-auditor: the Pittsburgh pilot, built narrower than its config says, so a few estimates run past the bound and three sit exactly on it."""

from cms import audit, check_answer

EXPECTED = audit("001")


def check(run):
    return check_answer(run, EXPECTED)
