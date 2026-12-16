"""Use case 010 of tc82-cms-error-auditor: the eastern Kentucky pilot, shrunk to a width that no longer matches its epsilon, which still sets the bound."""

from cms import audit, check_answer

EXPECTED = audit("010")


def check(run):
    return check_answer(run, EXPECTED)
