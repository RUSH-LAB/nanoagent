"""Use case 004 of lineage-license-check: Kansas drought and yield panel as CC0."""

from lineage import check as check_answer
from lineage import solve

EXPECTED = solve("004", "lineage.yml", "catalog.csv", "license_compatibility.csv", title="County Drought and Crop Yield Panel, Kansas 2000-2024", target="CC0-1.0")


def check(run):
    return check_answer(run, EXPECTED)
