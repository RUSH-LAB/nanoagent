"""Use case 003 of dependency-ordering: two workflow files with the same job names; the nightly one is asked about."""

from workflows import check_order, expected

EXPECTED = expected("003", "nightly.yml")


def check(run):
    return check_order(run, "003", "nightly.yml")
