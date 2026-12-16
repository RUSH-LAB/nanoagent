"""Use case 008 of lsh-ast-shingler: type-annotated functions with defaults and a keyword-only argument, whose return annotation comes after the body."""

from shingles import check_file, expected

EXPECTED = expected("008", "units.py", 2)


def check(run):
    return check_file(run, EXPECTED)
