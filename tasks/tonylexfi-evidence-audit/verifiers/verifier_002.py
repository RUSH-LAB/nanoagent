"""Use case 002 of tonylexfi-evidence-audit: cafe openings."""

from evidence import check as check_answer
from evidence import solve

EXPECTED = solve("002", "cafes-feature.md", "captures.jsonl")


def check(run):
    return check_answer(run, EXPECTED)
