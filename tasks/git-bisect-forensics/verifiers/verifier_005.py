"""Use case 005 of git-bisect-forensics."""

from culprit import check_culprit

EXPECTED = {"first_bad": "6a48b25dc0", "last_good": "9ffaa754d8", "skipped": []}


def check(run):
    return check_culprit(run, EXPECTED)
