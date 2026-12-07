"""Use case 001 of zl166-protocol-trace-repairer: the missing ship event, inserted before deliver."""

from repair import answer, check_answer, stated

# The state machine as the prompt states it: initial state, end states, (from, event, to).
MACHINE = stated("created", ["delivered", "cancelled"], [["created", "pay", "paid"], ["created", "cancel", "cancelled"], ["paid", "ship", "shipped"], ["paid", "refund", "cancelled"], ["shipped", "deliver", "delivered"]])
# The history as the prompt states it.
TRACE = ["pay", "deliver"]
EXPECTED = answer(MACHINE, TRACE)


def check(run):
    return check_answer(run, EXPECTED)
