"""Use case 005 of dead-end-escape-route: a link the person remembers erroring works now and lies on the shortest way, so the answer goes around it."""

from route import Case, right_workspace as right_workspace

# What the message says: the page to reach, and each (page, link) the person says failed.
CASE = Case("005", 'Ticket Submitted', [('Home', 'Open Partner Deals'), ('Invoice Archive', 'Express Lane'), ('Billing History', 'Open Usage Summary')])
EXPECTED = CASE.shortest_route()


def check(run):
    return CASE.check(run)
