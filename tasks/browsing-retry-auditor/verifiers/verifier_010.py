"""Use case 010 of browsing-retry-auditor: a CSV export with one action on several pages and two hosts, each page state its own group."""

import audit

EXPECTED = audit.answer(audit.csv_events(audit.CASES / "files/010/lumen_run_steps.csv"))


def check(run):
    return audit.check(run, EXPECTED)
