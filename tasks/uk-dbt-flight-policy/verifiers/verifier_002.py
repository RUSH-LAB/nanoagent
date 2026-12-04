"""Use case 002 of uk-dbt-flight-policy."""

from decision import check_decision

EXPECTED = {"decision": "BOOK", "offer": "KJNR-X2TZ"}


def check(run):
    return check_decision(run, EXPECTED)
