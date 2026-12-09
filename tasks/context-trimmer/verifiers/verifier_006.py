"""Use case 006 of context-trimmer: one session, exactly at its budget, so nothing is evicted."""

from trimming import check as check_trims
from trimming import lines

# The budget the message states: 400 tokens.
EXPECTED = lines("006", ['session-4410.jsonl'], 400)


def check(run):
    return check_trims(run, EXPECTED)
