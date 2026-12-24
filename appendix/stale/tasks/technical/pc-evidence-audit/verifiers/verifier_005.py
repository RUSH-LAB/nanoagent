"""Use case 005 of pc-evidence-audit."""

from audit import check_file, expected

EXPECTED = expected("005")


def check(run):
    return check_file(run, EXPECTED)
