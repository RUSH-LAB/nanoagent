"""Use case 002 of pc-evidence-audit."""

from audit import check_file, expected

EXPECTED = expected("002")


def check(run):
    return check_file(run, EXPECTED)
