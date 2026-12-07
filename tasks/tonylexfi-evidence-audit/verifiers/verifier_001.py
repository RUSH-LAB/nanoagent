"""Use case 001 of tonylexfi-evidence-audit: council budget."""

from evidence import check as check_answer
from evidence import solve

EXPECTED = solve("001", "budget-story-draft.md", "captures.jsonl")


def check(run):
    return check_answer(run, EXPECTED)
