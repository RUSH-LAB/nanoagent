"""Use case 007 of tc82-cms-error-auditor: the Boston pilot, whose rerun ingested one day twice, with an outage day holding only notes and a term under the minimum length."""

from cms import audit, check_answer

EXPECTED = audit("007")


def check(run):
    return check_answer(run, EXPECTED)
