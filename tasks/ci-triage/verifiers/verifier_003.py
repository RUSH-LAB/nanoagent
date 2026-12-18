"""Use case 003 of ci-triage: which tests are broken (since when, where, why) and which are flaky."""

import triage

EXPECTED = triage.expected_lines("003")


def check(run):
    return triage.check(run, EXPECTED)
