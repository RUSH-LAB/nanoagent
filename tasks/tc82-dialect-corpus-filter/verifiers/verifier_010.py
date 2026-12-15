"""Use case 010 of tc82-dialect-corpus-filter: the posts using an active Appalachia term."""

from dialect import check_lines, expected

EXPECTED = expected("010", {"Appalachia"})


def check(run):
    return check_lines(run, EXPECTED)
