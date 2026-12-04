"""Use case 001 of uk-dbt-flight-policy."""

from decision import check_decision

EXPECTED = {"decision": "BOOK", "offer": "U6UU-YSA2"}


def check(run):
    return check_decision(run, EXPECTED)
