"""Use case 004 of git-bisect-forensics."""

from culprit import check_culprit

EXPECTED = {"first_bad": "81eb9009ca", "last_good": "1520438a65", "skipped": ["12f362ce63", "0b040d6154"]}


def check(run):
    return check_culprit(run, EXPECTED)
