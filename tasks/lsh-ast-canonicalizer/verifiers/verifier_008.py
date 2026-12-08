"""Use case 008 of lsh-ast-canonicalizer."""

from renamed import check_renamed, expected

EXPECTED = expected("008")


def check(run):
    return check_renamed(run, "008", EXPECTED)
