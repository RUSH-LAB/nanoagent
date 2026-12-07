"""Use case 005 of zl166-protocol-trace-repairer: two problems, so no single change fixes it."""

from repair import answer, check_answer, events_export, xstate

# The state machine, the XState file the prompt attaches.
MACHINE = xstate("005", "shipment.machine.json")
# 1Z88A41's events, from the export the prompt attaches.
TRACE = events_export("005", "tracking_events.csv", "tracking_no", "1Z88A41")
EXPECTED = answer(MACHINE, TRACE)


def check(run):
    return check_answer(run, EXPECTED)
