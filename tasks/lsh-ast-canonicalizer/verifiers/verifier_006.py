"""Use case 006 of lsh-ast-canonicalizer."""

from renamed import check_renamed, expected

EXPECTED = expected("006")


def check(run):
    return check_renamed(run, "006", EXPECTED)
