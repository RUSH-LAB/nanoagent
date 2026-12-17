"""Use case 008 of tc82-dialect-corpus-filter: the posts using an active New York City term."""

from dialect import check_lines, expected

EXPECTED = expected("008", {"New York City"})


def check(run):
    return check_lines(run, EXPECTED)
