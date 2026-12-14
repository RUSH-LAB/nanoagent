"""Use case 009 of model-swap-audit: unbenchmarked claimed models, empty output, and exact matching."""

from audit import audit, check_file

EXPECTED = {"audit.csv": audit("009")}


def check(run):
    return check_file(run, EXPECTED)
