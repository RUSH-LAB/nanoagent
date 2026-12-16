"""Use case 008 of browsing-retry-auditor: a JSON Lines trace where parameter values keep their case and only the exact noise names are dropped."""

import audit

EXPECTED = audit.answer(audit.jsonl_events(audit.CASES / "files/008/tallyhome-run-0412.jsonl"))


def check(run):
    return audit.check(run, EXPECTED)
