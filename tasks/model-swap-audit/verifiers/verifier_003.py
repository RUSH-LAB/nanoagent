"""Use case 003 of model-swap-audit: every call's verdict in audit.csv."""

from audit import audit, check_file

EXPECTED = {"audit.csv": audit("003")}


def check(run):
    return check_file(run, EXPECTED)
