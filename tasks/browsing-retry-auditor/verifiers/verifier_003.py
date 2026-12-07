"""Use case 003 of browsing-retry-auditor: a run that crashed after a few steps: failures, but nothing retried."""

import audit

EXPECTED = audit.answer(audit.jsonl_events(audit.CASES / "files/003/run-2025-11-28-0915.jsonl"))


def check(run):
    return audit.check(run, EXPECTED)
