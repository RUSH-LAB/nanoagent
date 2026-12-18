"""Use case 002 of ci-triage: which tests are broken (since when, where, why) and which are flaky."""

import triage

EXPECTED = triage.expected_lines("002")


def check(run):
    return triage.check(run, EXPECTED)
