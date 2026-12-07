"""Use case 002 of zl166-protocol-trace-repairer: a doubled REPLY: deleting either copy works, and the earlier one is the fix."""

from repair import answer, check_answer, xstate

# The state machine, the XState file the prompt attaches.
MACHINE = xstate("002", "ticket.machine.json")
# The history as the prompt states it.
TRACE = ["ASSIGN", "REPLY", "REPLY", "CUSTOMER_REPLY", "RESOLVE", "CLOSE"]
EXPECTED = answer(MACHINE, TRACE)


def check(run):
    return check_answer(run, EXPECTED)
