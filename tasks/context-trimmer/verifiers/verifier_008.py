"""Use case 008 of context-trimmer: one session whose protected messages alone are over the budget."""

from trimming import check as check_trims
from trimming import lines

# The budget the message states: 300 tokens.
EXPECTED = lines("008", ['session-6001.jsonl'], 300)


def check(run):
    return check_trims(run, EXPECTED)
