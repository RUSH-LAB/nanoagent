"""Use case 004 of dependency-ordering: reusable workflow calls, needs written as a single name, a job no one needs."""

from workflows import check_order, expected

EXPECTED = expected("004", "pipeline.yml")


def check(run):
    return check_order(run, "004", "pipeline.yml")
