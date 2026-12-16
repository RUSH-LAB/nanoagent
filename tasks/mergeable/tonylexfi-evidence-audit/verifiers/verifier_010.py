"""Use case 010 of tonylexfi-evidence-audit: school bond."""

from evidence import check as check_answer
from evidence import solve

EXPECTED = solve("010", "school-bond-story.md", "captures.jsonl")


def check(run):
    return check_answer(run, EXPECTED)
