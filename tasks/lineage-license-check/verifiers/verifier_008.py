"""Use case 008 of lineage-license-check: North Sea port call emissions 2023 under CC BY-NC."""

from lineage import check as check_answer
from lineage import solve

EXPECTED = solve("008", "lineage.yml", "catalogue.csv", "license-compatibility.csv", title="North Sea port call emissions 2023", target="CC-BY-NC-4.0")


def check(run):
    return check_answer(run, EXPECTED)
