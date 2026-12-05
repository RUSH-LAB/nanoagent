"""Use case 004 of lsh-ast-canonicalizer."""

from renamed import check_renamed, expected

EXPECTED = expected("004")


def check(run):
    return check_renamed(run, "004", EXPECTED)
