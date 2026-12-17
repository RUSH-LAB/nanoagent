"""Use case 009 of tc82-dialect-corpus-filter: the posts using an active intensifier of any region."""

from dialect import check_lines, expected

EXPECTED = expected("009", None, "intensifier")


def check(run):
    return check_lines(run, EXPECTED)
