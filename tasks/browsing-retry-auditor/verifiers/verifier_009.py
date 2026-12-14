"""Use case 009 of browsing-retry-auditor: a plain text log where a pair that failed early is retried by every later attempt, even far apart."""

import audit

EXPECTED = audit.answer(audit.text_events(audit.CASES / "files/009/quillpay-agent.log"))


def check(run):
    return audit.check(run, EXPECTED)
