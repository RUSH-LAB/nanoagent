"""Use case 001 of lsh-ast-shingler: a FizzBuzz loop, its operators and comparisons among the nodes."""

from shingles import check_file, expected

EXPECTED = expected("001", "fizzbuzz.py", 3)


def check(run):
    return check_file(run, EXPECTED)
