from recon import check_reconciliation, reconcile_lines
from rundate import today

EXPECTED = reconcile_lines("008", today)


def check(run):
    return check_reconciliation(run, EXPECTED)
