"""Use case 005 of lsh-ast-shingler: conditional expressions, whose test comes first, and an f-string."""

from shingles import check_file, expected

EXPECTED = expected("005", "temps.py", 3)


def check(run):
    return check_file(run, EXPECTED)
