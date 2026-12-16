"""Use case 009 of lsh-ast-shingler: a match statement with sequence, or, star, capture and wildcard patterns and a guard."""

from shingles import check_file, expected

EXPECTED = expected("009", "commands.py", 3)


def check(run):
    return check_file(run, EXPECTED)
