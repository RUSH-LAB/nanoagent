"""Use case 002 of idi-flight-policy."""

from decision import check_decision

EXPECTED = {"decision": "BOOK", "offer": "REN7-RRRW"}


def check(run):
    return check_decision(run, EXPECTED)
