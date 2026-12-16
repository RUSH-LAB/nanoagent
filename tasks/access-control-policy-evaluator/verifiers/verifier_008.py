"""Use case 008 of access-control-policy-evaluator: memberships.csv and decisions.csv computed from its policy.json."""

from acl import check_files, expected

EXPECTED = expected("008")


def check(run):
    return check_files(run, EXPECTED)
