"""Use case 008 of tonylexfi-evidence-audit: dining hall hours."""

from evidence import check as check_answer
from evidence import solve

EXPECTED = solve("008", "dining-hall-story.md", "captures.jsonl")


def check(run):
    return check_answer(run, EXPECTED)
