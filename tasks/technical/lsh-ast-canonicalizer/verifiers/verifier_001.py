"""Use case 001 of lsh-ast-canonicalizer."""

from renamed import check_renamed, expected

EXPECTED = expected("001")


def check(run):
    return check_renamed(run, "001", EXPECTED)
