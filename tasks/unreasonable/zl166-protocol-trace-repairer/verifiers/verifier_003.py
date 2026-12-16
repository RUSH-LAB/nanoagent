"""Use case 003 of zl166-protocol-trace-repairer: a missing approval: approve and auto_approve both work, and approve comes first."""

from repair import answer, check_answer, events_export, xstate

# The state machine, the XState file the prompt attaches.
MACHINE = xstate("003", "expense.machine.json")
# ER-2207's events, from the export the prompt attaches.
TRACE = events_export("003", "events.csv", "report_id", "ER-2207")
EXPECTED = answer(MACHINE, TRACE)


def check(run):
    return check_answer(run, EXPECTED)
