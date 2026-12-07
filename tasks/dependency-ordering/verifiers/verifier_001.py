"""Use case 001 of dependency-ordering: jobs written out of order, deploy before build."""

from workflows import check_order, expected

EXPECTED = expected("001", "ci.yml")


def check(run):
    return check_order(run, "001", "ci.yml")
