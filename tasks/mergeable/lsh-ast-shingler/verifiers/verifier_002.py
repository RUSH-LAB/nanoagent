"""Use case 002 of lsh-ast-shingler: a decorated function with default arguments, whose decorator comes after its body."""

from shingles import check_file, expected

EXPECTED = expected("002", "retry.py", 2)


def check(run):
    return check_file(run, EXPECTED)
