"""Use case 009 of lineage-license-check: Irish pollinator habitat suitability under CC BY-SA."""

from lineage import check as check_answer
from lineage import solve

EXPECTED = solve("009", "lineage.yml", "sources-catalogue.csv", "license-compatibility.csv", title="Pollinator Habitat Suitability, Ireland", target="CC-BY-SA-4.0")


def check(run):
    return check_answer(run, EXPECTED)
