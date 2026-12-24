"""Use case 006 of lineage-license-check: Toronto rent vs. transit access index under CC BY."""

from lineage import check as check_answer
from lineage import solve

EXPECTED = solve("006", "lineage.yml", "data-catalogue.csv", "license-compatibility.csv", title="Toronto Rent vs. Transit Access Index", target="CC-BY-4.0")


def check(run):
    return check_answer(run, EXPECTED)
