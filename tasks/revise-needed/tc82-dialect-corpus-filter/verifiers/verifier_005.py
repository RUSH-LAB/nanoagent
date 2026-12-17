"""Use case 005 of tc82-dialect-corpus-filter: the posts using an active Southern US term."""

from dialect import check_lines, expected

EXPECTED = expected("005", {"Southern US"})


def check(run):
    return check_lines(run, EXPECTED)
