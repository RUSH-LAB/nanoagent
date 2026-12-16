"""Use case 008 of model-swap-audit: unverifiable precedence on tiny nonzero temperatures and non-probe prompt_ids."""

from audit import audit, check_file

EXPECTED = {"audit.csv": audit("008")}


def check(run):
    return check_file(run, EXPECTED)
