"""Use case 001 of context-trimmer: one session, over its budget by less than its first tool result."""

from trimming import check as check_trims
from trimming import lines

# The budget the message states: 1500 tokens.
EXPECTED = lines("001", ['session-0412.jsonl'], 1500)


def check(run):
    return check_trims(run, EXPECTED)
