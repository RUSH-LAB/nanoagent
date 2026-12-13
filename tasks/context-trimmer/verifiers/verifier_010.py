"""Use case 010 of context-trimmer: one session whose last user message is not its last line, with a system note mid-session."""

from trimming import check as check_trims
from trimming import lines

# The budget the message states: 250 tokens.
EXPECTED = lines("010", ['session-7788.jsonl'], 250)


def check(run):
    return check_trims(run, EXPECTED)
