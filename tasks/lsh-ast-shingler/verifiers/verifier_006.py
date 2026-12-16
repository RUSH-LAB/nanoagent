"""Use case 006 of lsh-ast-shingler: a one-line package init with fewer nodes than k, so there are no shingles at all."""

from shingles import check_file, expected

EXPECTED = expected("006", "__init__.py", 5)


def check(run):
    return check_file(run, EXPECTED)
