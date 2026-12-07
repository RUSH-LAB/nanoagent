"""Use case 004 of lsh-ast-shingler: a class with a docstring and methods, one node type per shingle."""

from shingles import check_file, expected

EXPECTED = expected("004", "stack.py", 1)


def check(run):
    return check_file(run, EXPECTED)
