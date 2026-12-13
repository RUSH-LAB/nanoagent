"""Use case 009 of context-trimmer: three sessions in one folder, each ending differently."""

from trimming import check as check_trims
from trimming import lines

# The budget the message states: 240 tokens.
EXPECTED = lines("009", ['logs/session-0987.jsonl', 'logs/session-1150.jsonl', 'logs/session-1203.jsonl'], 240)


def check(run):
    return check_trims(run, EXPECTED)
