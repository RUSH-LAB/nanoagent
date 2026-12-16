"""Use case 006 of tc82-dialect-corpus-filter: the posts using an active Midwest or Pittsburgh term."""

from dialect import check_lines, expected

EXPECTED = expected("006", {"Midwest", "Pittsburgh"})


def check(run):
    return check_lines(run, EXPECTED)
