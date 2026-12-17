"""Use case 002 of tc82-dialect-corpus-filter: the posts using an active Bay Area term, of which there are none."""

from dialect import check_lines, expected

EXPECTED = expected("002", {"Bay Area"})


def check(run):
    return check_lines(run, EXPECTED)
