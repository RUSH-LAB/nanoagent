"""Use case 004 of zl166-protocol-trace-repairer: the history is already valid."""

from repair import answer, check_answer, stated

# The state machine as the prompt states it: initial state, end states, (from, event, to).
MACHINE = stated("trial", ["cancelled", "expired"], [["trial", "convert", "active"], ["trial", "expire", "expired"], ["active", "pause", "paused"], ["paused", "resume", "active"], ["active", "cancel", "cancelled"]])
# The history as the prompt states it.
TRACE = ["convert", "pause", "resume", "cancel"]
EXPECTED = answer(MACHINE, TRACE)


def check(run):
    return check_answer(run, EXPECTED)
