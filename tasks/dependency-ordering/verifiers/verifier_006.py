"""Use case 006 of dependency-ordering: a product release: services that need each other's artifacts midway, so none can be finished before the next starts."""

from workflows import check_order, expected

EXPECTED = expected("006", "release.yml")


def check(run):
    return check_order(run, "006", "release.yml")
