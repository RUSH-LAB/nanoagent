"""Use case 010 of lsh-ast-canonicalizer."""

from renamed import check_renamed, expected

EXPECTED = expected("010")


def check(run):
    return check_renamed(run, "010", EXPECTED)
