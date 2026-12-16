"""Use case 010 of model-swap-audit: 22-call weekly production compliance batch covering all verdicts."""

from audit import audit, check_file

EXPECTED = {"audit.csv": audit("010")}


def check(run):
    return check_file(run, EXPECTED)
