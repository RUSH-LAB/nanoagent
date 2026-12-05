"""Use case 003 of uk-dbt-flight-policy."""

from decision import check_decisions
from policy import solve

EXPECTED = solve("003")


def check(run):
    return check_decisions(run, EXPECTED)
