"""Verifier for tonylexfi-vintage-guard case 004: the releases current at 2026-06-30T23:59:59Z for ['exports', 'imports', 'inventory_change'] (vintage.py)."""

from vintage import answer, check_answer

CUTOFF = "2026-06-30T23:59:59Z"
SERIES = ['exports', 'imports', 'inventory_change']
EXPECTED = answer("004", CUTOFF, SERIES)


def check(run):
    return check_answer(run, EXPECTED)
