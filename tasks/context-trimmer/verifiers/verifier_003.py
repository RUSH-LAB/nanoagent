"""Use case 003 of context-trimmer: the protected messages alone exceed the budget."""

from trimming import check as check_trims
from trimming import lines

# The budget the message states: 500 tokens.
EXPECTED = lines("003", ['session-1150.jsonl'], 500)


def check(run):
    return check_trims(run, EXPECTED)
