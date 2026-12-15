"""Use case 004 of tc82-dialect-corpus-filter: the posts using an active pronoun of Pittsburgh, Philadelphia or the Southern US."""

from dialect import check_lines, expected

EXPECTED = expected("004", {"Pittsburgh", "Philadelphia", "Southern US"}, "pronoun")


def check(run):
    return check_lines(run, EXPECTED)
