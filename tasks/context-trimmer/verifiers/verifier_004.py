"""Use case 004 of context-trimmer: two sessions, one exactly at the budget."""

from trimming import check as check_trims
from trimming import lines

# The budget the message states: 1000 tokens.
EXPECTED = lines("004", ['logs/session-2001.jsonl', 'logs/session-2002.jsonl'], 1000)


def check(run):
    return check_trims(run, EXPECTED)
