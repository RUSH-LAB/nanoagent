"""Use case 005 of uk-dbt-flight-policy."""

from decision import check_decision

EXPECTED = {"decision": "BOOK", "offer": "C4QH-MYYP"}


def check(run):
    return check_decision(run, EXPECTED)
