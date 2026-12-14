"""Use case 006 of browsing-retry-auditor: the dashboard's CSV export, sorted by result: the retries follow step order, not file order."""

import audit

EXPECTED = audit.answer(audit.csv_events(audit.CASES / "files/006/run_1187_steps.csv"))


def check(run):
    return audit.check(run, EXPECTED)
