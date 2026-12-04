"""Use case 003 of git-bisect-forensics."""

from culprit import check_culprit

EXPECTED = {"first_bad": "6eac5ca8fb", "last_good": "fb420075ac", "skipped": []}


def check(run):
    return check_culprit(run, EXPECTED)
