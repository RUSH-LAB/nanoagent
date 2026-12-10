"""Use case 008 of run-splits: the run in the case's GPX files, in kilometres as the message asks."""

from splits import answer, check_splits

EXPECTED = answer("008", "km")


def check(run):
    return check_splits(run, EXPECTED)
