"""Use case 009 of run-splits: the run in the case's GPX files, in miles as the message asks."""

from splits import answer, check_splits

EXPECTED = answer("009", "mi")


def check(run):
    return check_splits(run, EXPECTED)
