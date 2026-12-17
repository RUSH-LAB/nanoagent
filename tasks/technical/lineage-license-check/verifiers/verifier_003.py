"""Use case 003 of lineage-license-check: stream health report card under CC BY."""

from lineage import check as check_answer
from lineage import solve

EXPECTED = solve("003", "lineage.yml", "data-catalog.csv", "license-compatibility.csv", title="Stream Health Report Card 2024", target="CC-BY-4.0")


def check(run):
    return check_answer(run, EXPECTED)
