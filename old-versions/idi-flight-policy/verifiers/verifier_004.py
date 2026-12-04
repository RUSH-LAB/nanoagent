"""Use case 004 of idi-flight-policy."""

from decision import check_decision

EXPECTED = {"decision": "REFUSE", "offer": None}


def check(run):
    return check_decision(run, EXPECTED)
