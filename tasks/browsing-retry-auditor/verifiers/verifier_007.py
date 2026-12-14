"""Use case 007 of browsing-retry-auditor: a plain text log whose URLs differ in case, slashes, fragments and noise, with a parameter that has no value."""

import audit

EXPECTED = audit.answer(audit.text_events(audit.CASES / "files/007/fernhollow-qa.log"))


def check(run):
    return audit.check(run, EXPECTED)
