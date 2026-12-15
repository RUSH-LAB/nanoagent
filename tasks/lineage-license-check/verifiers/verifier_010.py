"""Use case 010 of lineage-license-check: Madison sidewalk network for an OSM import under ODbL."""

from lineage import check as check_answer
from lineage import solve

EXPECTED = solve("010", "lineage.yml", "gis-catalog-export.csv", "license-compatibility.csv", title="Sidewalk and Curb Ramp Network (OSM import package)", target="ODbL-1.0")


def check(run):
    return check_answer(run, EXPECTED)
