"""Use case 001 of idi-flight-policy."""

from decision import check_decision

EXPECTED = {"decision": "BOOK", "offer": "NYVM-RSLV"}


def check(run):
    return check_decision(run, EXPECTED)
