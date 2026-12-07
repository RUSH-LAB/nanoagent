"""Use case 002 of dependency-ordering: release and publish need each other."""

from workflows import check_order, expected

EXPECTED = expected("002", "release.yml")


def check(run):
    return check_order(run, "002", "release.yml")
