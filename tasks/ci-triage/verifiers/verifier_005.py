"""Use case 005 of ci-triage: which tests are broken (since when, where, why) and which are flaky."""

import triage

EXPECTED = triage.expected_lines("005")


def check(run):
    return triage.check(run, EXPECTED)
