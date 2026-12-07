"""Use case 005 of context-trimmer: a second system message, a human agent's handoff note, partway through."""

from trimming import check as check_trims
from trimming import lines

# The budget the message states: 250 tokens.
EXPECTED = lines("005", ['session-3318.jsonl'], 250)


def check(run):
    return check_trims(run, EXPECTED)
