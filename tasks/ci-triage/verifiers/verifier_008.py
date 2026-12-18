"""Use case 008 of ci-triage: which tests are broken (since when, where, why) and which are flaky."""

import triage

EXPECTED = triage.expected_lines("008")


def check(run):
    return triage.check(run, EXPECTED)
