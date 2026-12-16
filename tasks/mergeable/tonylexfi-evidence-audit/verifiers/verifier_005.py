"""Use case 005 of tonylexfi-evidence-audit: flu season."""

from evidence import check as check_answer
from evidence import solve

EXPECTED = solve("005", "flu-explainer.md", "captures.jsonl")


def check(run):
    return check_answer(run, EXPECTED)
