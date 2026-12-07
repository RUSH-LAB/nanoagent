"""Use case 004 of tonylexfi-evidence-audit: water rates."""

from evidence import check as check_answer
from evidence import solve

EXPECTED = solve("004", "water-rates-draft.md", "captures.jsonl")


def check(run):
    return check_answer(run, EXPECTED)
