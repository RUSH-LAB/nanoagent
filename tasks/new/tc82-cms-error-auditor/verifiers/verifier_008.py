"""Use case 008 of tc82-cms-error-auditor: the New York sketch, configured case sensitive but built lowercased, so the cased spellings fall under and the lowercase one runs over."""

from cms import audit, check_answer

EXPECTED = audit("008")


def check(run):
    return check_answer(run, EXPECTED)
