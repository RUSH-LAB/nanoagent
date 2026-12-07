"""Use case 002 of context-trimmer: every tool result goes and the oldest other messages follow."""

from trimming import check as check_trims
from trimming import lines

# The budget the message states: 500 tokens.
EXPECTED = lines("002", ['session-0977.jsonl'], 500)


def check(run):
    return check_trims(run, EXPECTED)
