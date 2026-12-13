"""Use case 007 of context-trimmer: one session where dropping every tool result is not enough and the second pass reaches an earlier user message."""

from trimming import check as check_trims
from trimming import lines

# The budget the message states: 280 tokens.
EXPECTED = lines("007", ['session-5122.jsonl'], 280)


def check(run):
    return check_trims(run, EXPECTED)
