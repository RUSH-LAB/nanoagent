"""Use case 007 of lsh-ast-canonicalizer."""

from renamed import check_renamed, expected

EXPECTED = expected("007")


def check(run):
    return check_renamed(run, "007", EXPECTED)
