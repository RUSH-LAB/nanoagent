"""Use case 003 of pc-evidence-audit."""

from audit import check_file, expected

EXPECTED = expected("003")


def check(run):
    return check_file(run, EXPECTED)
