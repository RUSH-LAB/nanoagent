"""Use case 004 of uk-dbt-flight-policy."""

from decision import check_decision

EXPECTED = {"decision": "FLAG_FOR_APPROVAL", "offer": "EAB7-QE9Q"}


def check(run):
    return check_decision(run, EXPECTED)
