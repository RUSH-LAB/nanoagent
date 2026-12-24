"""Use case 002 of lineage-license-check: heat vulnerability index under CC BY-SA."""

from lineage import check as check_answer
from lineage import solve

EXPECTED = solve("002", "lineage.yaml", "catalogue_export.csv", "licence-compatibility.csv", title="Heat Vulnerability Index, Greater Manchester LSOAs", target="CC-BY-SA-4.0")


def check(run):
    return check_answer(run, EXPECTED)
