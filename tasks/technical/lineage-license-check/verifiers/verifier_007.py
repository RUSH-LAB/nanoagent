"""Use case 007 of lineage-license-check: Bristol School Streets air quality under OGL."""

from lineage import check as check_answer
from lineage import solve

EXPECTED = solve("007", "lineage.yml", "data-catalogue-export.csv", "licence-compatibility.csv", title="School Streets air quality monitoring, 2025/26", target="OGL-UK-3.0")


def check(run):
    return check_answer(run, EXPECTED)
