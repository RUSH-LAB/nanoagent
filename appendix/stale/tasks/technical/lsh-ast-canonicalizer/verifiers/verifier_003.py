"""Use case 003 of lsh-ast-canonicalizer."""

from renamed import check_renamed, expected

EXPECTED = expected("003")


def check(run):
    return check_renamed(run, "003", EXPECTED)
