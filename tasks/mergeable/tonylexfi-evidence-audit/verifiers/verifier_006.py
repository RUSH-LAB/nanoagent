"""Use case 006 of tonylexfi-evidence-audit: transit newsletter."""

from evidence import check as check_answer
from evidence import solve

EXPECTED = solve("006", "transit-newsletter-feature.md", "captures.jsonl")


def check(run):
    return check_answer(run, EXPECTED)
