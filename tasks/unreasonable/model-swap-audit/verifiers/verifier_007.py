"""Use case 007 of model-swap-audit: punctuation, newline, leading space, case, and smart-quote near-misses."""

from audit import audit, check_file

EXPECTED = {"audit.csv": audit("007")}


def check(run):
    return check_file(run, EXPECTED)
