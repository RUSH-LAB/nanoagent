"""Use case 005 of lineage-license-check: Kenya health facility travel time under ODbL."""

from lineage import check as check_answer
from lineage import solve

EXPECTED = solve("005", "lineage.yml", "catalogue.csv", "license-compatibility.csv", title="Travel Time to Nearest Health Facility, Kenya", target="ODbL-1.0")


def check(run):
    return check_answer(run, EXPECTED)
