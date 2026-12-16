"""Use case 003 of lsh-ast-shingler: dict literals, whose keys all come before their values, and comprehensions."""

from shingles import check_file, expected

EXPECTED = expected("003", "grades.py", 4)


def check(run):
    return check_file(run, EXPECTED)
