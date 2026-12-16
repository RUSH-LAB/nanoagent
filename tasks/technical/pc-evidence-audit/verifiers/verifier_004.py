"""Use case 004 of pc-evidence-audit."""

from audit import check_file, expected

EXPECTED = expected("004")


def check(run):
    return check_file(run, EXPECTED)
