"""Use case 009 of ci-triage: which tests are broken (since when, where, why) and which are flaky."""

import triage

EXPECTED = triage.expected_lines("009")


def check(run):
    return triage.check(run, EXPECTED)
