"""Use case 001 of browsing-retry-auditor: a full overnight run's JSON Lines trace."""

import audit

EXPECTED = audit.answer(audit.jsonl_events(audit.CASES / "files/001/run-2025-11-28.jsonl"))


def check(run):
    return audit.check(run, EXPECTED)
