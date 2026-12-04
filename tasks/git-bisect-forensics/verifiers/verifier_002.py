"""Use case 002 of git-bisect-forensics."""

from culprit import check_culprit

EXPECTED = {"first_bad": "943b275ad2", "last_good": "7ac0bdc9f6", "skipped": []}


def check(run):
    return check_culprit(run, EXPECTED)
