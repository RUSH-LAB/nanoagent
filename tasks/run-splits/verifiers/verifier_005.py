"""Use case 005 of run-splits: the run in the case's GPX files, in miles as the message asks."""

from splits import answer, check_splits

EXPECTED = answer("005", "mi")


def check(run):
    return check_splits(run, EXPECTED)
