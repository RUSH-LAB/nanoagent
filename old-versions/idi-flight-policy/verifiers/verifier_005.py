"""Use case 005 of idi-flight-policy."""

from decision import check_decision

EXPECTED = {"decision": "HOLD", "offer": "Y4ZM-J5ZJ"}


def check(run):
    return check_decision(run, EXPECTED)
