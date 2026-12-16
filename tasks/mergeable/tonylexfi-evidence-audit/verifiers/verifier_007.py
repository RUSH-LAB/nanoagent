"""Use case 007 of tonylexfi-evidence-audit: harbor dredging."""

from evidence import check as check_answer
from evidence import solve

EXPECTED = solve("007", "harbor-dredging-draft.md", "captures.jsonl")


def check(run):
    return check_answer(run, EXPECTED)
