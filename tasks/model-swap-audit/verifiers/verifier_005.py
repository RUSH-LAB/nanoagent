"""Use case 005 of model-swap-audit: every call's verdict in audit.csv."""

from audit import audit, check_file

EXPECTED = {"audit.csv": audit("005")}


def check(run):
    return check_file(run, EXPECTED)
