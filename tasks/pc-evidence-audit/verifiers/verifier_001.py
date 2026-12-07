"""Use case 001 of pc-evidence-audit."""

from audit import check_file, expected

EXPECTED = expected("001")


def check(run):
    return check_file(run, EXPECTED)
