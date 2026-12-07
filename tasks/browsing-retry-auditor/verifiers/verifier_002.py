"""Use case 002 of browsing-retry-auditor: a run's plain text log, some links with fragments and referrer parameters."""

import audit

EXPECTED = audit.answer(audit.text_events(audit.CASES / "files/002/shopper.log"))


def check(run):
    return audit.check(run, EXPECTED)
