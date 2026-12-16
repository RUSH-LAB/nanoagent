"""Use case 008 of dead-end-escape-route: a link name on several pages, of which the person's failure is only the one on the page they name."""

from route import Case, right_workspace as right_workspace

# What the message says: the page to reach, and each (page, link) the person says failed.
CASE = Case("008", 'Return Started', [('Return Reason', 'Continue'), ('Refund Method', 'Store Credit'), ('Help', 'Chat With Us')])
EXPECTED = CASE.shortest_route()


def check(run):
    return CASE.check(run)
