"""Use case 006 of ci-triage: which tests are broken (since when, where, why) and which are flaky."""

import triage

EXPECTED = triage.expected_lines("006")


def check(run):
    return triage.check(run, EXPECTED)
