"""Use case 001 of lineage-license-check: bike share station demand under CC BY."""

from lineage import check as check_answer
from lineage import solve

EXPECTED = solve("001", "lineage.yml", "catalog_export.csv", "license-compatibility.csv", title="Bike Share Station Demand 2025", target="CC-BY-4.0")


def check(run):
    return check_answer(run, EXPECTED)
