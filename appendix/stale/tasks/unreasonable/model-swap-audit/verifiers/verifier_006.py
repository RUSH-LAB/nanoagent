"""Use case 006 of model-swap-audit: shared multi-model references and exact trailing-space matching."""

from audit import audit, check_file

EXPECTED = {"audit.csv": audit("006")}


def check(run):
    return check_file(run, EXPECTED)
