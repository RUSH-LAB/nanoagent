"""Use case 009 of tonylexfi-evidence-audit: rent burden investigation."""

from evidence import check as check_answer
from evidence import solve

EXPECTED = solve("009", "rent-burden-investigation.md", "captures.jsonl")


def check(run):
    return check_answer(run, EXPECTED)
