"""Use case 001 of git-bisect-forensics."""

from culprit import check_culprit

EXPECTED = {"first_bad": "714313ec08", "last_good": "717fd286b4", "skipped": []}


def check(run):
    return check_culprit(run, EXPECTED)
