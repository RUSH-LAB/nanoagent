"""Use case 007 of tc82-dialect-corpus-filter: the posts using an active New England food term."""

from dialect import check_lines, expected

EXPECTED = expected("007", {"New England"}, "food")


def check(run):
    return check_lines(run, EXPECTED)
