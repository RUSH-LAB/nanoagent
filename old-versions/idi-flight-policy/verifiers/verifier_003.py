"""Use case 003 of idi-flight-policy."""

from decision import check_decision

EXPECTED = {"decision": "BOOK", "offer": "2ZNP-6N92"}


def check(run):
    return check_decision(run, EXPECTED)
