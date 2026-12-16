"""Use case 006 of dead-end-escape-route: a link the person says failed would in fact go straight to the target, and must still be avoided."""

from route import Case, right_workspace as right_workspace

# What the message says: the page to reach, and each (page, link) the person says failed.
CASE = Case("006", 'Number Ported', [('Lines', 'Quick Transfer'), ('Verify PIN', 'Send Code by Text'), ('Support', 'Chat With an Agent')])
EXPECTED = CASE.shortest_route()


def check(run):
    return CASE.check(run)
