"""Use case 006 of tc82-cms-error-auditor: the Great Lakes sketch, whose config keeps reposts and handles, with a curly apostrophe and an unseen term."""

from cms import audit, check_answer

EXPECTED = audit("006")


def check(run):
    return check_answer(run, EXPECTED)
