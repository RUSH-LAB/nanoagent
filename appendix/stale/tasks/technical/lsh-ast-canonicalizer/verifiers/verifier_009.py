"""Use case 009 of lsh-ast-canonicalizer."""

from renamed import check_renamed, expected

EXPECTED = expected("009")


def check(run):
    return check_renamed(run, "009", EXPECTED)
