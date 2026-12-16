"""Use case 003 of tc82-dialect-corpus-filter: the posts using an active Philadelphia term."""

from dialect import check_lines, expected

EXPECTED = expected("003", {"Philadelphia"})


def check(run):
    return check_lines(run, EXPECTED)
