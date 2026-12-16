"""Use case 003 of tonylexfi-evidence-audit: school enrollment."""

from evidence import check as check_answer
from evidence import solve

EXPECTED = solve("003", "schools-draft.md", "captures.jsonl")


def check(run):
    return check_answer(run, EXPECTED)
