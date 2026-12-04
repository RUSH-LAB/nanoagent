"""Use case 003 of uk-dbt-flight-policy."""

from decision import check_decision

EXPECTED = {"decision": "REFUSE", "offer": None}


def check(run):
    return check_decision(run, EXPECTED)
