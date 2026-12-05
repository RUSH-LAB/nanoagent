"""Use case 002 of lsh-ast-canonicalizer."""

from renamed import check_renamed, expected

EXPECTED = expected("002")


def check(run):
    return check_renamed(run, "002", EXPECTED)
