"""Use case 001 of tc82-dialect-corpus-filter: the posts using an active Pittsburgh term."""

from dialect import check_lines, expected

EXPECTED = expected("001", {"Pittsburgh"})


def check(run):
    return check_lines(run, EXPECTED)
