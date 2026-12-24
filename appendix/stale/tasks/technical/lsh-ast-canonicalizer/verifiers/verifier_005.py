"""Use case 005 of lsh-ast-canonicalizer."""

from renamed import check_renamed, expected

EXPECTED = expected("005")


def check(run):
    return check_renamed(run, "005", EXPECTED)
