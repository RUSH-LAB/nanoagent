"""Use case 005 of browsing-retry-auditor: a trace where one page appears with and without a parameter that matters."""

import audit

EXPECTED = audit.answer(audit.jsonl_events(audit.CASES / "files/005/trace.jsonl"))


def check(run):
    return audit.check(run, EXPECTED)
