"""Use case 003 of tc82-cms-error-auditor: the Philadelphia sketch, whose config gives no epsilon, so the bound comes from the width."""

from cms import audit, check_answer

EXPECTED = audit("003")


def check(run):
    return check_answer(run, EXPECTED)
