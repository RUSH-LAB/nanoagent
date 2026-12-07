"""Use case 004 of browsing-retry-auditor: the test dashboard's CSV export of a run."""

import audit

EXPECTED = audit.answer(audit.csv_events(audit.CASES / "files/004/run_4471_export.csv"))


def check(run):
    return audit.check(run, EXPECTED)
